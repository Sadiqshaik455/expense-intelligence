USE expense_intelligence;

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX uq_users_email (email)
);

INSERT INTO users (name, email, password_hash)
SELECT 'Legacy Data', '__legacy__', '!'
WHERE NOT EXISTS (SELECT 1 FROM users WHERE email = '__legacy__');

SET @legacy_user_id = (SELECT user_id FROM users WHERE email = '__legacy__');

ALTER TABLE categories ADD COLUMN user_id INT NULL;
UPDATE categories SET user_id = @legacy_user_id WHERE user_id IS NULL;
ALTER TABLE categories MODIFY COLUMN user_id INT NOT NULL;
ALTER TABLE categories DROP INDEX uq_categories_name;
ALTER TABLE categories ADD UNIQUE INDEX uq_categories_user_name (user_id, category_name);
ALTER TABLE categories ADD CONSTRAINT fk_categories_user FOREIGN KEY (user_id) REFERENCES users(user_id);

ALTER TABLE expenses ADD COLUMN user_id INT NULL;
UPDATE expenses SET user_id = @legacy_user_id WHERE user_id IS NULL;
ALTER TABLE expenses MODIFY COLUMN user_id INT NOT NULL;
ALTER TABLE expenses ADD INDEX idx_expenses_user_date (user_id, expense_date);
ALTER TABLE expenses ADD CONSTRAINT fk_expenses_user FOREIGN KEY (user_id) REFERENCES users(user_id);

ALTER TABLE income ADD COLUMN user_id INT NULL;
UPDATE income SET user_id = @legacy_user_id WHERE user_id IS NULL;
ALTER TABLE income MODIFY COLUMN user_id INT NOT NULL;
ALTER TABLE income ADD INDEX idx_income_user_date (user_id, income_date);
ALTER TABLE income ADD CONSTRAINT fk_income_user FOREIGN KEY (user_id) REFERENCES users(user_id);
