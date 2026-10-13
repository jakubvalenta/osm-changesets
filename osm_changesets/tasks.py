import io
import logging

from celery import Celery
from django.conf import settings
from django.core.cache import cache
from staticmap import CircleMarker, Polygon, StaticMap

logger = logging.getLogger(__name__)

app = Celery(
    "tasks",
    broker=settings.CELERY_BROKER,
    broker_connection_retry_on_startup=True,
    task_time_limit=30,
)


@app.task
def render_png(
    id: int,
    max_lat: float,
    max_lon: float,
    min_lat: float,
    min_lon: float,
    color: str = "blue",
):
    logger.info("Rendering PNG for changeset %d", id)
    static_map = StaticMap(800, 500)
    if min_lat == max_lat and min_lon == max_lon:
        static_map.add_marker(CircleMarker((min_lon, min_lat), color=color, width=10))
    else:
        static_map.add_polygon(
            Polygon(
                [
                    (min_lon, min_lat),
                    (min_lon, max_lat),
                    (max_lon, max_lat),
                    (max_lon, min_lat),
                    (min_lon, min_lat),
                ],
                fill_color=None,
                outline_color=color,
            )
        )
    image = static_map.render()
    buf = io.BytesIO()
    image.save(buf, "PNG")
    cache.set(f"changeset:{id}:png", buf.getvalue(), 30 * 3600)


def get_png(id: int) -> bytes | None:
    return cache.get(f"changeset:{id}:png")


def get_svg(id: int) -> str | None:
    return cache.get(f"changeset:{id}:svg")
