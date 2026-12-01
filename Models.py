from datetime import datetime, timezone
import enum

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class UserRole(str, enum.Enum):
    STUDENT = "student"
    PARENT = "parent"
    ADMIN = "admin"


class SubscriptionStatus(str, enum.Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    REFUNDED = "refunded"


class DiscountType(str, enum.Enum):
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"


class LinkStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class LessonContentType(str, enum.Enum):
    VIDEO = "video"
    ARTICLE = "article"
    PDF = "pdf"


class AttemptStatus(str, enum.Enum):
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    TIMED_OUT = "timed_out"


class TicketCategory(str, enum.Enum):
    BILLING = "billing"
    TECHNICAL = "technical"
    EXAM_ISSUE = "exam_issue"
    ACCOUNT = "account"
    OTHER = "other"


class TicketStatus(str, enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"



class TimestampMixin:
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


promo_code_plans = Table(
    "promo_code_plans",
    Base.metadata,
    Column(
        "promo_code_id",
        Integer,
        ForeignKey("promo_codes.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "subscription_plan_id",
        Integer,
        ForeignKey("subscription_plans.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)



class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hash_password = Column(String(255), nullable=False)
    role = Column(String(20), default=UserRole.STUDENT.value, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    last_login = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    personal_info = relationship(
        "UserPersonalInfo",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    backup_user_info = relationship(
        "BackupUser",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    parent_info = relationship(
        "StudentParentInfo",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    subscriptions = relationship(
        "UserSubscription",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    activity_logs = relationship(
        "UserActivityLog",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    notifications = relationship(
        "Notification",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    parent_links = relationship(
        "ParentStudentLink",
        foreign_keys="ParentStudentLink.parent_id",
        back_populates="parent",
        cascade="all, delete-orphan",
    )
    student_links = relationship(
        "ParentStudentLink",
        foreign_keys="ParentStudentLink.student_id",
        back_populates="student",
        cascade="all, delete-orphan",
    )
    course_enrollments = relationship(
        "CourseEnrollment",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    exam_attempts = relationship(
        "ExamAttempt",
        back_populates="student",
        cascade="all, delete-orphan",
    )


class BackupUser(Base, TimestampMixin):
    __tablename__ = "backup_users"

    id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    email = Column(String(255), unique=True, index=True)
    hash_password = Column(String(255), nullable=False)

    user = relationship("User", back_populates="backup_user_info")


class UserPersonalInfo(Base, TimestampMixin):
    __tablename__ = "user_personal_info"

    id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    first_name = Column(String(100))
    last_name = Column(String(100))
    address = Column(String(255))
    phone_number = Column(String(30))

    user = relationship("User", back_populates="personal_info")


class StudentParentInfo(Base, TimestampMixin):
    __tablename__ = "student_parent_info"

    id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    parent_name = Column(String(150), nullable=False)
    parent_email = Column(String(255))
    parent_phone_number = Column(String(30))

    user = relationship("User", back_populates="parent_info")


class UserActivityLog(Base, TimestampMixin):
    __tablename__ = "user_activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    activity = Column(String(255), nullable=False)

    user = relationship("User", back_populates="activity_logs")


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="notifications")


class ParentStudentLink(Base, TimestampMixin):
    __tablename__ = "parent_student_links"
    __table_args__ = (
        UniqueConstraint("parent_id", "student_id", name="uq_parent_student_link"),
    )

    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    student_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    relationship_type = Column(String(30), default="guardian", nullable=False)
    invite_code = Column(String(10), unique=True, nullable=False)
    status = Column(String(20), default=LinkStatus.PENDING.value, nullable=False)
    can_view = Column(Boolean, default=True, nullable=False)
    can_manage_billing = Column(Boolean, default=False, nullable=False)

    parent = relationship(
        "User", foreign_keys=[parent_id], back_populates="parent_links"
    )
    student = relationship(
        "User", foreign_keys=[student_id], back_populates="student_links"
    )




class SubscriptionPlan(Base, TimestampMixin):
    __tablename__ = "subscription_plans"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(10), default="NGN", nullable=False)
    duration_days = Column(Integer, default=30, nullable=False)
    trial_days = Column(Integer, default=0, nullable=False)
    max_courses = Column(Integer, nullable=False)
    can_access_cbt = Column(Boolean, default=False, nullable=False)
    can_download = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    sort_order = Column(Integer, default=0, nullable=False)

    subscriptions = relationship("UserSubscription", back_populates="plan")
    promo_codes = relationship(
        "PromoCode", secondary=promo_code_plans, back_populates="applicable_plans"
    )


class UserSubscription(Base, TimestampMixin):
    __tablename__ = "user_subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    plan_id = Column(
        Integer,
        ForeignKey("subscription_plans.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    status = Column(
        String(20), default=SubscriptionStatus.ACTIVE.value, nullable=False
    )
    start_date = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    end_date = Column(DateTime(timezone=True), nullable=False)

    user = relationship("User", back_populates="subscriptions")
    plan = relationship("SubscriptionPlan", back_populates="subscriptions")


class PaymentTransaction(Base, TimestampMixin):
    __tablename__ = "payment_transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    subscription_id = Column(
        Integer,
        ForeignKey("user_subscriptions.id", ondelete="SET NULL"),
        nullable=True,
    )
    reference = Column(String(100), unique=True, index=True, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(10), default="NGN", nullable=False)
    status = Column(String(20), default=PaymentStatus.PENDING.value, nullable=False)
    provider = Column(String(50), nullable=True)

    user = relationship("User")
    subscription = relationship("UserSubscription")


class PromoCode(Base, TimestampMixin):
    __tablename__ = "promo_codes"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    description = Column(String(255), nullable=False)
    discount_type = Column(
        String(20), default=DiscountType.PERCENTAGE.value, nullable=False
    )
    discount_value = Column(Numeric(10, 2), nullable=False)
    max_discount = Column(Numeric(10, 2), nullable=True)
    max_total_uses = Column(Integer, nullable=True)
    current_uses = Column(Integer, default=0, nullable=False)
    max_uses_per_user = Column(Integer, default=1, nullable=True)
    min_order_amount = Column(Numeric(10, 2), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    valid_from = Column(DateTime(timezone=True), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)

    applicable_plans = relationship(
        "SubscriptionPlan", secondary=promo_code_plans, back_populates="promo_codes"
    )
    usages = relationship(
        "PromoCodeUsage", back_populates="promo_code", cascade="all, delete-orphan"
    )

    @property
    def is_currently_valid(self) -> bool:
        now = datetime.now(timezone.utc)
        if not self.is_active:
            return False
        if now < self.valid_from:
            return False
        if self.expires_at and now >= self.expires_at:
            return False
        if self.max_total_uses is not None and self.current_uses >= self.max_total_uses:
            return False
        return True


class PromoCodeUsage(Base, TimestampMixin):
    __tablename__ = "promo_code_usages"

    id = Column(Integer, primary_key=True, index=True)
    promo_code_id = Column(
        Integer,
        ForeignKey("promo_codes.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    payment_id = Column(
        Integer,
        ForeignKey("payment_transactions.id", ondelete="SET NULL"),
        nullable=True,
    )
    discount_applied = Column(Numeric(10, 2), nullable=False)

    promo_code = relationship("PromoCode", back_populates="usages")
    user = relationship("User")
    payment = relationship("PaymentTransaction")



class Course(Base, TimestampMixin):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    thumbnail_url = Column(String(500), nullable=True)
    is_published = Column(Boolean, default=False, nullable=False)

    modules = relationship(
        "CourseModule",
        back_populates="course",
        order_by="CourseModule.order_index",
        cascade="all, delete-orphan",
    )
    enrollments = relationship(
        "CourseEnrollment",
        back_populates="course",
        cascade="all, delete-orphan",
    )
    exams = relationship(
        "Exam",
        back_populates="course",
        cascade="all, delete-orphan",
    )


class CourseEnrollment(Base, TimestampMixin):
    __tablename__ = "course_enrollments"
    __table_args__ = (
        UniqueConstraint("user_id", "course_id", name="uq_user_course_enrollment"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    course_id = Column(
        Integer, ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    enrolled_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="course_enrollments")
    course = relationship("Course", back_populates="enrollments")


class CourseModule(Base, TimestampMixin):
    __tablename__ = "course_modules"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(
        Integer, ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    order_index = Column(Integer, default=1, nullable=False)
    is_published = Column(Boolean, default=True, nullable=False)

    course = relationship("Course", back_populates="modules")
    lessons = relationship(
        "Lesson",
        back_populates="module",
        order_by="Lesson.order_index",
        cascade="all, delete-orphan",
    )


class Lesson(Base, TimestampMixin):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(
        Integer,
        ForeignKey("course_modules.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title = Column(String(200), nullable=False)
    content_type = Column(
        String(20), default=LessonContentType.VIDEO.value, nullable=False
    )
    video_url = Column(String(500), nullable=True)
    attachment_url = Column(String(500), nullable=True)
    text_content = Column(Text, nullable=True)
    duration_seconds = Column(Integer, default=0, nullable=False)
    order_index = Column(Integer, default=1, nullable=False)
    is_free_preview = Column(Boolean, default=False, nullable=False)
    is_published = Column(Boolean, default=True, nullable=False)

    module = relationship("CourseModule", back_populates="lessons")
    progress_records = relationship(
        "LessonProgress", back_populates="lesson", cascade="all, delete-orphan"
    )
    comments = relationship(
        "LessonComment", back_populates="lesson", cascade="all, delete-orphan"
    )


class LessonProgress(Base, TimestampMixin):
    __tablename__ = "lesson_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "lesson_id", name="uq_user_lesson_progress"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    lesson_id = Column(
        Integer, ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False
    )
    watched_seconds = Column(Integer, default=0, nullable=False)
    is_completed = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User")
    lesson = relationship("Lesson", back_populates="progress_records")


class LessonComment(Base, TimestampMixin):
    """Allows students and teachers to discuss and reply under specific lessons."""

    __tablename__ = "lesson_comments"

    id = Column(Integer, primary_key=True, index=True)
    lesson_id = Column(
        Integer, ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    parent_comment_id = Column(
        Integer, ForeignKey("lesson_comments.id", ondelete="CASCADE"), nullable=True
    )
    body = Column(Text, nullable=False)
    is_pinned = Column(Boolean, default=False, nullable=False)

    lesson = relationship("Lesson", back_populates="comments")
    user = relationship("User")
    replies = relationship(
        "LessonComment",
        backref="parent_comment",
        remote_side=[id],
        cascade="all, delete-orphan",
        single_parent=True,
    )



class Exam(Base, TimestampMixin):
    __tablename__ = "exams"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(
        Integer, ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title = Column(String(200), nullable=False)
    instructions = Column(Text, nullable=True)
    duration_minutes = Column(Integer, default=60, nullable=False)
    passing_score = Column(Numeric(5, 2), default=50.00, nullable=False)
    max_attempts = Column(Integer, default=1, nullable=True)
    shuffle_questions = Column(Boolean, default=True, nullable=False)
    is_published = Column(Boolean, default=False, nullable=False)

    course = relationship("Course", back_populates="exams")
    questions = relationship(
        "Question",
        back_populates="exam",
        order_by="Question.order_index",
        cascade="all, delete-orphan",
    )
    attempts = relationship(
        "ExamAttempt", back_populates="exam", cascade="all, delete-orphan"
    )


class Question(Base, TimestampMixin):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(
        Integer, ForeignKey("exams.id", ondelete="CASCADE"), index=True, nullable=False
    )
    question_text = Column(Text, nullable=False)
    option_a = Column(Text, nullable=False)
    option_b = Column(Text, nullable=False)
    option_c = Column(Text, nullable=True)
    option_d = Column(Text, nullable=True)
    correct_option = Column(String(1), nullable=False)
    marks = Column(Numeric(5, 2), default=1.00, nullable=False)
    explanation = Column(Text, nullable=True)
    order_index = Column(Integer, default=1, nullable=False)

    exam = relationship("Exam", back_populates="questions")


class ExamAttempt(Base, TimestampMixin):
    __tablename__ = "exam_attempts"
    __table_args__ = (Index("ix_exam_attempt_user_exam", "user_id", "exam_id"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    exam_id = Column(
        Integer, ForeignKey("exams.id", ondelete="CASCADE"), nullable=False
    )
    started_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    expires_at = Column(DateTime(timezone=True), nullable=False)
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(
        String(20), default=AttemptStatus.IN_PROGRESS.value, nullable=False
    )
    score = Column(Numeric(5, 2), nullable=True)
    total_marks = Column(Numeric(5, 2), nullable=True)
    passed = Column(Boolean, nullable=True)

    student = relationship("User", back_populates="exam_attempts")
    exam = relationship("Exam", back_populates="attempts")
    answers = relationship(
        "StudentAnswer", back_populates="attempt", cascade="all, delete-orphan"
    )

    @property
    def is_timed_out(self) -> bool:
        if self.submitted_at is not None:
            return False
        return datetime.now(timezone.utc) >= self.expires_at


class StudentAnswer(Base, TimestampMixin):
    __tablename__ = "student_answers"
    __table_args__ = (
        UniqueConstraint("attempt_id", "question_id", name="uq_attempt_question"),
    )

    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(
        Integer,
        ForeignKey("exam_attempts.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    question_id = Column(
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    selected_option = Column(String(1), nullable=True)
    is_correct = Column(Boolean, nullable=True)

    attempt = relationship("ExamAttempt", back_populates="answers")
    question = relationship("Question")



class SupportTicket(Base, TimestampMixin):
    """Tracks customer support, billing complaints, and technical issues."""

    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, index=True)
    ticket_number = Column(String(30), unique=True, index=True, nullable=False)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    subject = Column(String(200), nullable=False)
    category = Column(String(30), default=TicketCategory.OTHER.value, nullable=False)
    priority = Column(String(20), default=TicketPriority.MEDIUM.value, nullable=False)
    status = Column(String(20), default=TicketStatus.OPEN.value, nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User")
    messages = relationship(
        "TicketMessage",
        back_populates="ticket",
        order_by="TicketMessage.created_at",
        cascade="all, delete-orphan",
    )


class TicketMessage(Base, TimestampMixin):
    """Individual messages inside a SupportTicket conversation."""

    __tablename__ = "ticket_messages"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(
        Integer,
        ForeignKey("support_tickets.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    sender_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    message = Column(Text, nullable=False)
    attachment_url = Column(String(500), nullable=True)
    is_admin_reply = Column(Boolean, default=False, nullable=False)

    ticket = relationship("SupportTicket", back_populates="messages")
    sender = relationship("User")
