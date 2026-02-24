from django.dispatch import Signal

# --- accounts ---
user_locked          = Signal()  # args: instance, user, metadata
user_role_changed    = Signal()  # args: instance, user, metadata

# --- partners ---
partner_link_created     = Signal()  # args: instance, user, metadata
partner_link_deactivated = Signal()  # args: instance, user, metadata

# --- jobs ---
job_created        = Signal()  # args: instance, user, metadata
job_published      = Signal()  # args: instance, user, metadata
job_cancelled      = Signal()  # args: instance, user, metadata
job_status_changed = Signal()  # args: instance, user, metadata

# --- transport units ---
unit_assigned_to_driver = Signal()  # args: instance, user, metadata
unit_status_changed     = Signal()  # args: instance, user, metadata
unit_completed          = Signal()  # args: instance, user, metadata

# --- access control ---
qr_generated  = Signal()  # args: instance, user, metadata
qr_validated  = Signal()  # args: instance, user, metadata

# --- planning ---
timeslot_reserved = Signal()  # args: instance, user, metadata