# Privacy and consent

Use fictional data only. Age is self-declared. The provider records a simulated verification after affirmative consent. It accepts no identity documents. The account holder accepts the participation terms, adult requirement and privacy notice separately from optional sensitive matching. Disabling sensitive consent and saving deletes those answers.

The chosen name, age, city and short biography are visible in selected introductions. Aggregates can reveal patterns, particularly with few responses. Shared hobby labels require the candidate’s visibility choice. Other selected answers require both users to enable sharing in the match. Revocation applies to subsequent fetches. It cannot erase what another person has already seen.

Passwords use Argon2id. Random session tokens are stored by digest, expire after one day and use Secure, HttpOnly and SameSite Strict cookies. Logout revokes every session for the account. An exact Origin and custom request header are required for writes. Per-process IP limits protect auth and write routes. SQL parameters are bound. Access logging is disabled in Compose.

Fernet encrypts survey values, preferences, reports, score snapshots and messages. This is server-side encryption. Emails, profile fields, linkage metadata, index numbers and service ratings remain readable to database operators. A compromised application server can access keys. Use a secrets manager and reviewed rotation procedures before deployment.

The admin endpoint returns aggregates. Service satisfaction is suppressed below five ratings. The demo user can use ordinary user functions on its own profile. Access to the local demo password gives control of that account. There is no unrestricted admin endpoint for chat, survey answers or reports.

Profile provides JSON export and account deletion. Database cascades remove linked content, including chat and reports. Backups, abuse evidence retention, consent renewal, inference resistance and incident response require a separate policy and evaluation before any real pilot.
