class TaskSealError(Exception):
    """A user-actionable TaskSeal failure."""


class NotInitializedError(TaskSealError):
    """Raised when the project has no TaskSeal configuration."""


class NotGitRepositoryError(TaskSealError):
    """Raised when a Git-backed operation runs outside a repository."""


class InvalidCheckpointError(TaskSealError):
    """Raised when a checkpoint cannot be decoded or validated."""

