# app/models/hobby_stats.py
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class HobbyStats(Base):
    """
    Статистика хобби пользователя.
    Хранит информацию о хобби, уровне, стрике и целях.
    """
    __tablename__ = "hobby_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Связь с пользователем (один к одному)
    user_id = Column(String, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Хобби
    hobby_name = Column(String(100), nullable=True)  # Название хобби (например, "Рисование")
    hobby_description = Column(Text, nullable=True)  # Описание хобби
    
    # Уровень (можно реализовать систему уровней)
    level = Column(Integer, default=1)
    level_name = Column(String(50), default="Новичок")  # Например: "Новичок", "Любитель", "Профи"
    
    # Стрик (дни подряд)
    streak = Column(Integer, default=0)  # Текущий стрик
    best_streak = Column(Integer, default=0)  # Лучший стрик за всё время
    last_activity_date = Column(DateTime, nullable=True)  # Дата последней активности
    
    # Цель
    goal = Column(Text, nullable=True)  # Цель пользователя (например, "Рисовать каждый день 30 минут")
    goal_progress = Column(Integer, default=0)  # Прогресс выполнения цели (в днях)
    goal_target = Column(Integer, default=30)  # Цель в днях (например, 30 дней)
    
    # Общее количество дней занятий
    total_days = Column(Integer, default=0)
    
    # Связь с пользователем
    user = relationship("User", back_populates="hobby_stats")
    
    def __repr__(self):
        return f"<HobbyStats user_id={self.user_id} streak={self.streak}>"