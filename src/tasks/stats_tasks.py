from datetime import date, datetime, timezone, timedelta
from celery.utils.log import get_task_logger
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker

from src.core.celery_app import celery_app
from src.core.config import settings
from src.models.order import Order
from src.models.daily_stats import DailyStats

logger = get_task_logger(__name__)

SYNC_DATABASE_URL = settings.SQLALCHEMY_DATABASE_URI.replace("+asyncpg", "")


@celery_app.task
def recalculate_daily_stats(target_date: str | None = None):
    """Recalculate daily stats for a given date (default: yesterday)."""
    engine = create_engine(SYNC_DATABASE_URL)
    Session = sessionmaker(bind=engine)

    with Session() as session:
        if target_date:
            stats_date = datetime.strptime(target_date, "%Y-%m-%d").date()
        else:
            stats_date = date.today() - timedelta(days=1)

        start_of_day = datetime.combine(stats_date, datetime.min.time(), tzinfo=timezone.utc)
        end_of_day = datetime.combine(stats_date, datetime.max.time(), tzinfo=timezone.utc)

        result = session.query(
            func.count(Order.id).label("total_orders"),
            func.coalesce(func.sum(Order.total_amount), 0).label("total_revenue")
        ).filter(
            Order.created_at >= start_of_day,
            Order.created_at <= end_of_day
        ).first()

        total_orders = result.total_orders or 0
        total_revenue = float(result.total_revenue or 0)

        existing = session.query(DailyStats).filter(DailyStats.date == stats_date).first()
        if existing:
            existing.total_orders = total_orders
            existing.total_revenue = total_revenue
        else:
            new_stats = DailyStats(
                date=stats_date,
                total_orders=total_orders,
                total_revenue=total_revenue
            )
            session.add(new_stats)

        session.commit()

        logger.info(f"Daily stats for {stats_date}: {total_orders} orders, ${total_revenue:.2f} revenue")

    return {"date": str(stats_date), "total_orders": total_orders, "total_revenue": total_revenue}
