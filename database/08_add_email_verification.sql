USE expense_intelligence;

ALTER TABLE users
    ADD COLUMN email_verified BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN email_otp_hash VARCHAR(255) NULL,
    ADD COLUMN email_otp_expires_at DATETIME NULL;
