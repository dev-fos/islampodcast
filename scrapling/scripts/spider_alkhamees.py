# -*- coding: utf-8 -*-
import logging

from scrapling.spiders import Spider, Response

from utils import abs_url, build_session, output_file, parse_duration, playlist_name, text_of

logger = logging.getLogger(__name__)


class OthmanalkhameesM4aSpider(Spider):
    name = "Othmanalkhamees_m4a_spider"
    owner = "عثمان-الخميس"
    playlist = ""
    allowed_domains = {"othmanalkhamees.com"}
    start_urls = ["https://www.othmanalkhamees.com/lesson/562"]
    concurrent_requests = 1
    concurrent_requests_per_domain = 1
    download_delay = 1.0
    log_file = "Alkhamees_spider.log"

    def configure_sessions(self, manager):
        manager.add("default", build_session())

    async def parse(self, response: Response):
        if not self.playlist:
            self.playlist = playlist_name(
                response,
                fallback=self.name,
                suffixes=(" - الشيخ عثمان الخميس",),
            )

        links = response.css('a[href*="part="]::attr(href)').getall()

        for href in links:
            url = abs_url(response.url, href)
            if url:
                yield response.follow(url, callback=self.parse_episode)

        if not links:
            # الصفحة نفسها أول جزء، مفيش لينكات تانية
            yield response.follow(abs_url(response.url, "?part=1"), callback=self.parse_episode)

    async def parse_episode(self, response: Response):
        episodes = response.css("div.grid div.bg-white")
        if not episodes:
            logger.warning("مفيش حلقات في الصفحة: %s", response.url)
            return

        for episode in episodes:
            # العنوان جوه <a> داخل <h3>، فـ h3::text بيرجع فاضي ولازم h3 ::text
            title = text_of(" ".join(episode.css("h3 ::text").getall()))
            mp3 = abs_url(response.url, episode.css("div.flex a::attr(href)").get())
            duration = parse_duration(text_of(episode.css("div.absolute.bottom-1 ::text").get()))

            if not mp3:
                logger.warning("حلقة بدون رابط mp3 في %s: %s", response.url, title)
            yield {"title": title, "mp3": mp3, "duration": duration}


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    spider = OthmanalkhameesM4aSpider()
    result = spider.start()
    target = output_file(spider.owner, spider.playlist, spider.name)
    result.items.to_jsonl(target)
    print(f"Saved to {target}")
