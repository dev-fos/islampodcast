# -*- coding: utf-8 -*-
import logging

from scrapling.spiders import Spider, Request, Response

from utils import abs_url, build_session, output_file, parse_duration, playlist_name, text_of

logger = logging.getLogger(__name__)


class BinbazMp3Spider(Spider):
    name = "binbaz_mp3_spider"
    owner = "ابن-باز"
    playlist = ""
    allowed_domains = {"binbaz.org.sa"}
    start_urls = ["https://binbaz.org.sa/fatwas/kind/2"]
    concurrent_requests = 1
    concurrent_requests_per_domain = 1
    download_delay = 1.0
    log_file = "binbaz_spider.log"

    def configure_sessions(self, manager):
        manager.add("default", build_session())

    async def parse(self, response: Response):
        if not self.playlist:
            self.playlist = playlist_name(response, fallback=self.name)

        for episode in response.css(".box__body__element h1 a::attr(href)").getall():
            yield response.follow(episode, sid="default", callback=self.parse_episode)

        next_page = response.css('li a[rel="next"]::attr(href)').get()
        if next_page:
            yield Request(abs_url(response.url, next_page), sid="default", callback=self.parse)

    async def parse_episode(self, response: Response):
        title = text_of(response.css("h1::text").get())
        mp3 = abs_url(response.url, response.css('.box__body a[href$=".mp3"]::attr(href)').get())
        duration = parse_duration(text_of(response.css("div.jp-duration::text").get()))

        if not mp3:
            logger.warning("حلقة بدون رابط mp3: %s", response.url)

        yield {"title": title, "mp3": mp3, "duration": duration}


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    spider = BinbazMp3Spider(crawldir="spider", interval=600.0)
    result = spider.start(use_uvloop=True)
    target = output_file(spider.owner, spider.playlist, spider.name)
    result.items.to_jsonl(target)
    print(f"Saved to {target}")
