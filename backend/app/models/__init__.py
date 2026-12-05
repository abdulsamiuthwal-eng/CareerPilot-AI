from app.models.mixins import (
    TimestampMixin, SoftDeleteMixin, AuditMixin, VersionMixin,
    PrimaryKeyMixin, TenantMixin, TenantOptionalMixin,
)

from app.models.user import (
    User, Role, Permission, Session, OAuthAccount,
    LoginHistory, AuditLog, SecuritySettings, NotificationPreference,
    UserStatus, AuthProvider,
)
from app.models.resume import (
    Resume, ResumeVersion, ResumeSection, ResumeSkill,
    ResumeExperience, ResumeEducation, ResumeProject,
    ResumeCertificate, ResumeLanguage, ResumeAnalytics,
    ResumeProcessingJob, FileStorage,
    ProcessingStatus, StorageProvider,
)
from app.models.ats import (
    ATSReport, ATSScore, JobDescription, Keyword,
    MatchedSkill, MissingSkill, ProjectScore,
    FormattingIssue, GrammarIssue, ReadabilityMetric,
    ResumeRecommendation,
    ATSStatus, SkillCategory, KeywordType, EmploymentType,
)
from app.models.ai_documents import (
    PromptTemplate, PromptHistory, ResumeOptimization, AIResumeVersion,
    CoverLetter, ResumeComparison, DocumentFeedback, AIRecommendation,
    AIProvider, OptimizationStatus, CoverLetterTone,
    ResumeTargetRole, GenerationType,
)
from app.models.interview import (
    InterviewSession, InterviewQuestion, VoiceInterview,
    InterviewType, InterviewDifficulty, InterviewStatus, ResponseType,
)
from app.models.learning import (
    LearningRoadmap, RoadmapWeek, RecommendedCourse, SkillGap,
    CareerGoal, UserCertificate, CareerAnalytics,
    RoadmapStatus, SkillLevel, GoalStatus,
)
from app.models.notifications import (
    Notification, NotificationTemplate, PushDevice,
    NotificationChannel, NotificationPriority, NotificationCategory, NotificationStatus,
)
from app.models.activity import (
    ActivityLog, ErrorLog, ExtendedAuditLog,
    ActivityType, ActivitySeverity,
)
from app.models.system import (
    AppSetting, SystemConfig, LLMRequestLog, DataRetentionPolicy, ConversationMemory,
    ConfigType, MaintenanceStatus,
)
from app.models.job_matching import (
    JobMatch, Recommendation, SavedJob,
    MatchStatus, RecommendationCategory,
)

__all__ = [
    # Mixins
    "TimestampMixin", "SoftDeleteMixin", "AuditMixin", "VersionMixin",
    "PrimaryKeyMixin", "TenantMixin", "TenantOptionalMixin",

    # User
    "User", "Role", "Permission", "Session", "OAuthAccount",
    "LoginHistory", "AuditLog", "SecuritySettings", "NotificationPreference",
    "UserStatus", "AuthProvider",

    # Resume
    "Resume", "ResumeVersion", "ResumeSection", "ResumeSkill",
    "ResumeExperience", "ResumeEducation", "ResumeProject",
    "ResumeCertificate", "ResumeLanguage", "ResumeAnalytics",
    "ResumeProcessingJob", "FileStorage",
    "ProcessingStatus", "StorageProvider",

    # ATS
    "ATSReport", "ATSScore", "JobDescription", "Keyword",
    "MatchedSkill", "MissingSkill", "ProjectScore",
    "FormattingIssue", "GrammarIssue", "ReadabilityMetric",
    "ResumeRecommendation",
    "ATSStatus", "SkillCategory", "KeywordType", "EmploymentType",

    # AI Documents
    "PromptTemplate", "PromptHistory", "ResumeOptimization", "AIResumeVersion",
    "CoverLetter", "ResumeComparison", "DocumentFeedback", "AIRecommendation",
    "AIProvider", "OptimizationStatus", "CoverLetterTone",
    "ResumeTargetRole", "GenerationType",

    # Interview
    "InterviewSession", "InterviewQuestion", "VoiceInterview",
    "InterviewType", "InterviewDifficulty", "InterviewStatus", "ResponseType",

    # Learning
    "LearningRoadmap", "RoadmapWeek", "RecommendedCourse", "SkillGap",
    "CareerGoal", "UserCertificate", "CareerAnalytics",
    "RoadmapStatus", "SkillLevel", "GoalStatus",

    # Notifications
    "Notification", "NotificationTemplate", "PushDevice",
    "NotificationChannel", "NotificationPriority", "NotificationCategory", "NotificationStatus",

    # Activity
    "ActivityLog", "ErrorLog", "ExtendedAuditLog",
    "ActivityType", "ActivitySeverity",

    # System
    "AppSetting", "SystemConfig", "LLMRequestLog", "DataRetentionPolicy", "ConversationMemory",
    "ConfigType", "MaintenanceStatus",

    # Job Matching
    "JobMatch", "Recommendation", "SavedJob",
    "MatchStatus", "RecommendationCategory",
]
