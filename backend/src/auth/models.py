from sqlalchemy import String, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column

from backend.src.base_model import Base


# class MembershipPlan(str, enum.Enum):
#     BASIC = "basic"
#     VIP = "vip"


class User(Base):
    __tablename__ = "users"  
    
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    # membership_plan: Mapped[MembershipPlan] = mapped_column(
    #     Enum(MembershipPlan),
    #     default=MembershipPlan.BASIC,
    #     nullable=False
    # )
