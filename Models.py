
from sqlalchemy.orm import foreign, relationship, backref, primaryjoin, remote, column_property,declarative_base, func
import datetime 
from datetime import timedelta, timezone
import enum
from sqlalchemy import ( Boolean,
                         Column,
                         Index,
                         Integer,
                         Numeric,
                         String, 
                         ForeignKey,
                         Text,
                         UniqueConstraint,
                         DateTime, 
                         func, 
                
                         )
Base = declarative_base()
class User_role(Base):
    STUDENT = "student"
    PARENT = "parent"
    ADMIN = "admin"
class UserSub(str , enum.Enum):   
    ACTIVE = "active",
    EXPIRED = "expired",
    CANCELLED = "cancelled" 
class Payment_status(str, enum.Enum):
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
class TimestampMixin:
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )       
class User(Base, TimestampMixin):
    __tablename__ ="users"
    id = Column(Integer, primary_key=True, index=True, nullable= False)
    username = Column(String, unique=True, index=True , nullable=False)
    email = Column(String, unique=True, index=True , nullable=False)
    hash_password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    role = Column(String, default=User_role.STUDENT, nullable=False)
    is_active= Column(Boolean=True, default=True, nullable=False)
    is_verified= Column(Boolean=True, default=False, nullable=False)
    last_login = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    personal_info = relationship("UserPersonalInfo", backref=backref("user", uselist=False), uselist=False, cascade="all, delete-orphan")
    backup_user_info = relationship("BackupUser", backref=backref("user", uselist=False), uselist=False, cascade="all, delete-orphan")
    parent_info = relationship("StudentParentInfo", backref=backref("user", uselist=False), uselist=False, cascade="all, delete-orphan")
    parent_student_link = relationship("ParentStudentLink", backref=backref("user", uselist=False), uselist=True, cascade="all, delete-orphan")
    subscription = relationship("UserSubscription", backref=backref("user", uselist=False), uselist=False, cascade="all, delete-orphan")
    activity_logs = relationship("UserActivityLog", backref=backref("user", uselist=False), uselist=True, cascade="all, delete-orphan")
    subscritions= relationship("UserSubscription", backref=backref("user", uselist=False), uselist=True, cascade="all, delete-orphan")
    notification=relationship("Notification", backref=backref("user", uselist=False), uselist=True,cascade="all, delete-orphan")
class BackupUser(Base, TimestampMixin):
    __tablename__ = "backup_users"
    id = Column(Integer, primary_key=True, index=True, foreign_key="users.id")
    email = Column(String, unique=True, index=True)
    hash_password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
class UserPersonalInfo(Base, TimestampMixin):
    __tablename__ = "user_personal_info"
    id = Column(Integer, primary_key=True, index=True, foreign_key="users.id")
    first_name = Column(String)
    last_name = Column(String)
    address = Column(String)
    phone_number = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
class StudentParentInfo(Base, TimestampMixin):
    __tablename__ = "student_parent_info"
    id = Column(Integer, primary_key=True, index=True, foreign_key="users.id")
    parent_name = Column(String, nullable=False)
    parent_email = Column(String)
    parent_phone_number = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
class UserActivityLog(Base, TimestampMixin):
    __tablename__ = "user_activity_log"
    id = Column(Integer, primary_key=True, index=True, foreign_key="users.id")
    activity = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
class UserSubscription(Base, TimestampMixin):
    __tablename__ = "user_subscription"
    id = Column(Integer, primary_key=True, index=True, foreign_key="users.id")
    subscription_type = Column(String)
    user_suscription_id= Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    plan=relationship("SubscriptionPlan", back_populates="subcription")
    subscription_start_date = Column(DateTime(timezone=True), server_default=func.now())
    subscription_end_date = Column(DateTime(timezone=True), server_default=func.now() + timedelta(days=30))  
class Notification(Base):
    __tablename__ = "notification"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    message = Column(String)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())    
class ParentStudentLink(Base, TimestampMixin):
    __tablename__ = "parent_student_link"
    __table_args__ = (
        UniqueConstraint('parent_id', 'student_id', name='unique_parent_student_link'),
    )
    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable= False, Unique=True)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, Unique= True)
    relationship_user=Column(String(30), default="guardian", nullable=False)
    invite_code= Column(String(10), unique=True, nullable=False)
    status= Column(String(20), default=LinkStatus.PENDING.value, nullable=False)
    can_view= Column(Boolean, default=True)
    can_manage_billing= Column(Boolean, default=False)
    parent = relationship("User", foreign_keys=[parent_id], backref=backref("parent_links", cascade="all, delete-orphan"))
    student = relationship("User", foreign_keys=[student_id], backref=backref("student_links", cascade="all, delete-orphan"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
class SubscriptionPlan(Base, TimestampMixin):
    __tablename__ = "subscription_plan"
    id = Column(Integer, primary_key=True, index=True)
    slug= Column(String(50), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    price= Column(Numeric, nullable=False)
    currency= Column(String(10), default= "NGN", nullable=False)
    duration= Column(Integer, default= "30", nullable=False)
    subscription_name = Column(String, nullable=False)
    subscription_price = Column(Integer, nullable=False)
    subscription_duration_days = Column(Integer, nullable=False)
    trial_days= Column(Integer, default=0, nullable=False)
    max_courses= Column(Integer, nullable=False)
    can_access_cbt= Column(Boolean, default=False)
    can_download= Column(Boolean, default= False)
    is_active= Column(Boolean, default=True)
    sort_order= Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    subcription=relationship("UserSubscription", back_populates="plan")
class PromoCode(Base, TimestampMixin):
    __tablename__ = "promo_code"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, nullable=False)
    description= Column( String, nullable= False)
    

    discount_type = Column(String,default= DiscountType.PERCENTAGE.value, nullable=False)
    discount_value = Column(Numeric(10, 2), nullable=False)
    max_discount= Column(Numeric(10, 2), nullable=True)
    application_plan_id= Column(Integer, ForeignKey("subscription_plan.id"), nullable=True)
    max_uses= Column(Integer,nullable=True)
    max_uses_per_user= Column(Integer,default=1 ,nullable=True)
    min_order_amount=Column(Numeric(10, 2), nullable=True)
    valid_from = Column(DateTime(timezone=True), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    applicable_plan= relationship("SubscriptionPlan", secondary="promo_code_plan", back_populates="promo_codes")
    usage=relationship("PromoCodeUsage", back_populates="promo_code", cascade="all, delete-orphan")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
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
    promo_code_id = Column(Integer, ForeignKey("promo_codes.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    payment_id = Column(Integer, ForeignKey("payment_transactions.id", ondelete="SET NULL"), nullable=True)
    discount_applied = Column(Numeric(10, 2), nullable=False)

    promo_code = relationship("PromoCode", back_populates="usages")
    user = relationship("User")  
class CourseModule(Base, TimestampMixin):
    __tablename__ = "course_module"
    id = Column(Integer, primary_key=True, index=True)
    module_name = Column(String, nullable=False)
    module_description = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())    
class Course(Base, TimestampMixin):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, index=True, nullable=False)  # e.g., "MTH101"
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
class LessonContentType(str, enum.Enum):
    VIDEO = "video"
    ARTICLE = "article"
    PDF = "pdf"


class Lesson(Base, TimestampMixin):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(
        Integer, ForeignKey("course_modules.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title = Column(String(200), nullable=False)
    content_type = Column(String(20), default=LessonContentType.VIDEO.value, nullable=False)
    video_url = Column(String(500), nullable=True)
    attachment_url = Column(String(500), nullable=True)  # PDF notes/worksheets
    text_content = Column(Text, nullable=True)
    duration_seconds = Column(Integer, default=0, nullable=False)
    order_index = Column(Integer, default=1, nullable=False)
    is_free_preview = Column(Boolean, default=False, nullable=False)
    is_published = Column(Boolean, default=True, nullable=False)
    module = relationship("CourseModule", back_populates="lessons")
    progress_records = relationship(
        "LessonProgress", back_populates="lesson", cascade="all, delete-orphan"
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
class LessonContentType(str, enum.Enum):
    VIDEO = "video"
    ARTICLE = "article"
    PDF = "pdf"


class Lesson(Base, TimestampMixin):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(
        Integer, ForeignKey("course_modules.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title = Column(String(200), nullable=False)
    content_type = Column(String(20), default=LessonContentType.VIDEO.value, nullable=False)
    video_url = Column(String(500), nullable=True)
    attachment_url = Column(String(500), nullable=True)  # PDF notes/worksheets
    text_content = Column(Text, nullable=True)
    duration_seconds = Column(Integer, default=0, nullable=False)
    order_index = Column(Integer, default=1, nullable=False)
    is_free_preview = Column(Boolean, default=False, nullable=False)
    is_published = Column(Boolean, default=True, nullable=False)
    module = relationship("CourseModule", back_populates="lessons")
    progress_records = relationship(
        "LessonProgress", back_populates="lesson", cascade="all, delete-orphan"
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
    completed_at = Column(DateTime(timezone=True), nullable= False)
    user = relationship("User")
    lesson = relationship("Lesson", back_populates="progress_records")
class AttemptStatus(str, enum.Enum):
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    TIMED_OUT = "timed_out"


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
    max_attempts = Column(Integer, default=1, nullable=True)  # None = unlimited practice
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


class ExamAttempt(Base, TimestampMixin):
    __tablename__ = "exam_attempts"
    __table_args__ = (
        Index("ix_exam_attempt_user_exam", "user_id", "exam_id"),
    )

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
    lesson = relationship("Lesson")
    user = relationship("User")
    replies = relationship(
        "LessonComment",
        backref="parent_comment",
        remote_side=[id],
        cascade="all, delete-orphan",
        single_parent=True,
    )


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
        Integer, ForeignKey("support_tickets.id", ondelete="CASCADE"), index=True, nullable=False
    )
    sender_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    message = Column(Text, nullable=False)
    attachment_url = Column(String(500), nullable=True)  # e.g., payment receipt screenshot
    is_admin_reply = Column(Boolean, default=False, nullable=False)


    ticket = relationship("SupportTicket", back_populates="messages")
    sender = relationship("User")  
