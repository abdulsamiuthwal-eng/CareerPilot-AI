from app.models.activity import (
    ActivityLog,
    ActivitySeverity,
    ActivityType,
    ErrorLog,
    ExtendedAuditLog,
)
from app.models.ai_documents import (
    AIProvider,
    AIRecommendation,
    AIResumeVersion,
    CoverLetter,
    CoverLetterTone,
    DocumentFeedback,
    GenerationType,
    OptimizationStatus,
    PromptHistory,
    PromptTemplate,
    ResumeComparison,
    ResumeOptimization,
    ResumeTargetRole,
)
from app.models.ats import (
    ATSReport,
    ATSScore,
    ATSStatus,
    EmploymentType,
    FormattingIssue,
    GrammarIssue,
    JobDescription,
    Keyword,
    KeywordType,
    MatchedSkill,
    MissingSkill,
    ProjectScore,
    ReadabilityMetric,
    ResumeRecommendation,
    SkillCategory,
)
from app.models.interview import (
    InterviewDifficulty,
    InterviewQuestion,
    InterviewSession,
    InterviewStatus,
    InterviewType,
    ResponseType,
    VoiceInterview,
)
from app.models.job_matching import (
    JobMatch,
    MatchStatus,
    Recommendation,
    RecommendationCategory,
    SavedJob,
)
from app.models.learning import (
    CareerAnalytics,
    CareerGoal,
    GoalStatus,
    LearningRoadmap,
    RecommendedCourse,
    RoadmapStatus,
    RoadmapWeek,
    SkillGap,
    SkillLevel,
    UserCertificate,
)
from app.models.mixins import (
    AuditMixin,
    PrimaryKeyMixin,
    SoftDeleteMixin,
    TenantMixin,
    TenantOptionalMixin,
    TimestampMixin,
    VersionMixin,
)
from app.models.notifications import (
    Notification,
    NotificationCategory,
    NotificationChannel,
    NotificationPriority,
    NotificationStatus,
    NotificationTemplate,
    PushDevice,
)
from app.models.resume import (
    FileStorage,
    ProcessingStatus,
    Resume,
    ResumeAnalytics,
    ResumeCertificate,
    ResumeEducation,
    ResumeExperience,
    ResumeLanguage,
    ResumeProcessingJob,
    ResumeProject,
    ResumeSection,
    ResumeSkill,
    ResumeVersion,
    StorageProvider,
)
from app.models.system import (
    AppSetting,
    ConfigType,
    ConversationMemory,
    DataRetentionPolicy,
    LLMRequestLog,
    MaintenanceStatus,
    SystemConfig,
)
from app.models.user import (
    AuditLog,
    AuthProvider,
    LoginHistory,
    NotificationPreference,
    OAuthAccount,
    Permission,
    Role,
    SecuritySettings,
    Session,
    User,
    UserStatus,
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
