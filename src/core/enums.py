from enum import Enum, auto
from typing import Any

class AutoNameEnum(Enum):
    """
    Base enum that automatically generates names 
    and provides useful utility methods
    """
    def _generate_next_value_(name, start, count, last_values):
        return name.lower()

    @classmethod
    def values(cls):
        """Return all values of the enum"""
        return list(cls.__members__.values())

    @classmethod
    def names(cls):
        """Return all names of the enum"""
        return list(cls.__members__.keys())

    @classmethod
    def has_value(cls, value: Any) -> bool:
        """Check if a value exists in the enum"""
        return value in [e.value for e in cls]

class ServiceType(AutoNameEnum):
    """Enum for different types of services in the platform"""
    USER = auto()
    COURSE = auto()
    BUSINESS = auto()
    RECOMMENDATION = auto()
    NOTIFICATION = auto()

class Environment(AutoNameEnum):
    """Deployment environment types"""
    DEVELOPMENT = auto()
    STAGING = auto()
    PRODUCTION = auto()
    TESTING = auto()

class UserRole(AutoNameEnum):
    """Roles for users in the educational platform"""
    STUDENT = auto()
    INSTRUCTOR = auto()
    ADMIN = auto()
    CONTENT_CREATOR = auto()
    SUPPORT = auto()

class CourseStatus(AutoNameEnum):
    """Status of courses in the platform"""
    DRAFT = auto()
    PUBLISHED = auto()
    ARCHIVED = auto()
    IN_PROGRESS = auto()

class NotificationType(AutoNameEnum):
    """Types of notifications in the system"""
    EMAIL = auto()
    SMS = auto()
    PUSH = auto()
    IN_APP = auto()

class RecommendationType(AutoNameEnum):
    """Types of recommendations"""
    COURSE = auto()
    LEARNING_PATH = auto()
    SKILL_ENHANCEMENT = auto()
    PERSONALIZED = auto()

class RequestMethod(AutoNameEnum):
    """HTTP Request Methods"""
    GET = auto()
    POST = auto()
    PUT = auto()
    DELETE = auto()
    PATCH = auto()
    OPTIONS = auto()

class LogLevel(AutoNameEnum):
    """Logging levels for the application"""
    DEBUG = auto()
    INFO = auto()
    WARNING = auto()
    ERROR = auto()
    CRITICAL = auto()

class CircuitBreakerStatus(AutoNameEnum):
    """Status of circuit breaker for services"""
    CLOSED = auto()
    OPEN = auto()
    HALF_OPEN = auto()

class AuthenticationMethod(AutoNameEnum):
    """Authentication methods supported"""
    JWT = auto()
    OAUTH2 = auto()
    SSO = auto()
    API_KEY = auto()

class DataSourceType(AutoNameEnum):
    """Types of data sources in the platform"""
    DATABASE = auto()
    API = auto()
    FILE = auto()
    EXTERNAL_SERVICE = auto()

class ModelType(AutoNameEnum):
    """Types of ML models in the platform"""
    RECOMMENDATION = auto()
    CLASSIFICATION = auto()
    CLUSTERING = auto()
    REGRESSION = auto()
    DEEP_LEARNING = auto() 