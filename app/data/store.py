# Temporary in-memory storage for users and tasks.
# Data will be lost when the application restarts.

# Stores all registered users using their unique user ID.
users = {}

# Stores all tasks using their unique task ID.
tasks = {}

# Maintains unique IDs for newly created users and tasks.
user_id_counter = 1
task_id_counter = 1 

# Track consecutive failed login attempts for each username.
failed_login_attempts = {}

# Store the timestamp until which a username is blocked.
blocked_users = {}