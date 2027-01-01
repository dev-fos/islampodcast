# -*- coding: utf-8 -*-
import logging

from scrapling.spiders import Spider, Response

from utils import abs_url, build_session, output_file, parse_duration, playlist_name, text_of

logger = logging.getLogger(__name__)

START_URL = (
    "https://khaledalsabt.com/interpretations/category/348/"
    "%C2%A0%D8%B4%D8%B1%D8%AD-%D9%83%D8%AA%D8%A7%D8%A8-%D8%A7%D9%84%D9%85%D8%B5%D8%A8%D8%A7%D8%AD-"
    "%D8%A7%D9%84%D9%85%D9%86%D9%8A%D8%B1-%D9%81%D9%8A-%D8%AA%D9%87%D8%B0%D9%8A%D8%A8-"
    "%D8%AA%D9%81%D8%B3%D9%8A%D8%B1-%D8%A7%D8%A8%D9%86-%D9%83%D8%AB%D9%8A%D8%B1"
)

CATEGORY_SELECTOR = "div.row.tafseer_category.list-item"
EPISODE_SELECTOR = "div.row.tafseer.list-item"
TITLE_SELECTOR = "p.card__title.card__title--no-border.single-line::text"
LINK_SELECTOR = "div.d-flex.align-items-center.utility__padding__left--2em a::attr(href)"


class khaledalsabtMp3Spider(Spider):
    name = "khaledalsabt_mp3_spider"
    owner = "خالد-السبت"
    playlist = ""
    allowed_domains = {"khaledalsabt.com"}
    start_urls = [START_URL]
    concurrent_requests = 1
    concurrent_requests_per_domain = 1
    download_delay = 1.0
    development_mode = False

    def configure_sessions(self, manager):
        manager.add("default", build_session())

    async def parse(self, response: Response):
        """صفحة تصنيف: نجيب كل قسم، ولو فيه صفحة تالية نكمل عليها."""
        if not self.playlist:
            self.playlist = playlist_name(
                response,
                fallback=self.name,
                suffixes=("- الموقع الرسمي للشيخ أ. د. خالد السبت",),
            )

        for category in response.css(CATEGORY_SELECTOR):
            url = abs_url(response.url, category.css(LINK_SELECTOR).get())
            title = text_of(category.css(TITLE_SELECTOR).get())
            if url:
                yield response.follow(
                    url,
                    sid="default",
                    callback=self.parse_episode,
                    meta={"category": title},
                    priority=1,
                )

        next_page = response.css('li a[rel="next"]::attr(href)').get()
        if next_page:
            yield response.follow(
                abs_url(response.url, next_page),
                callback=self.parse,
                meta=response.meta,
                priority=1,
            )

    async def parse_episode(self, response: Response):
        """صفحة قسم: نجيب الحلقات ونفتح كل حلقة عشان المدة."""
        category = response.meta.get("category", "")

        for episode in response.css(EPISODE_SELECTOR):
            url = abs_url(response.url, episode.css(LINK_SELECTOR).get())
            name = text_of(episode.css(TITLE_SELECTOR).get())
            mp3 = abs_url(response.url, episode.css("div.col.d-flex.align-items-center a::attr(href)").get())

            if not url:
                logger.warning("حلقة بدون رابط في %s: %s", response.url, name)
                continue

            yield response.follow(
                url,
                sid="default",
                callback=self.parse_episode_2,
                meta={"category": category, "url": url, "mp3": mp3, "name": name},
                priority=1,
            )

        next_page = response.css('li a[rel="next"]::attr(href)').get()
        if next_page:
            yield response.follow(
                abs_url(response.url, next_page),
                callback=self.parse_episode,
                meta=response.meta,
                priority=2,
            )

    async def parse_episode_2(self, response: Response):
        """صفحة الحلقة نفسها: نستخرج المدة ونطلع النتيجة النهائية."""
        meta = response.meta
        duration = parse_duration(text_of(response.css("div.jp-duration::text").get()))
        name = meta.get("name", "")
        category = meta.get("category", "")

        yield {
            "url": meta.get("url", ""),
            "mp3": meta.get("mp3", ""),
            "duration": duration,
            "title": f"{category} - {name}" if category else name,
        }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    spider = khaledalsabtMp3Spider()
    result = spider.start()
    target = output_file(spider.owner, spider.playlist, spider.name)
    result.items.to_jsonl(target)
    print(f"Saved to {target}")
