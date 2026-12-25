USE expense_intelligence;

INSERT INTO users (name, email, password_hash)
VALUES ('Legacy Data', '__legacy__', '!')
ON DUPLICATE KEY UPDATE user_id = user_id;

INSERT INTO categories
(user_id, category_name, category_type, description)
VALUES
((SELECT user_id FROM users WHERE email='__legacy__'), 'Food', 'Essential', 'Daily food and groceries'),
((SELECT user_id FROM users WHERE email='__legacy__'), 'Rent', 'Essential', 'House or room rent'),
((SELECT user_id FROM users WHERE email='__legacy__'), 'Electricity', 'Essential', 'Electricity bills'),
((SELECT user_id FROM users WHERE email='__legacy__'), 'Water', 'Essential', 'Water bills'),
((SELECT user_id FROM users WHERE email='__legacy__'), 'Transportation', 'Essential', 'Travel expenses'),
((SELECT user_id FROM users WHERE email='__legacy__'), 'Education', 'Essential', 'Study-related expenses'),
((SELECT user_id FROM users WHERE email='__legacy__'), 'Medicine', 'Essential', 'Healthcare expenses'),
((SELECT user_id FROM users WHERE email='__legacy__'), 'Shopping', 'Non-Essential', 'Clothes and accessories'),
((SELECT user_id FROM users WHERE email='__legacy__'), 'Entertainment', 'Non-Essential', 'Movies and games'),
((SELECT user_id FROM users WHERE email='__legacy__'), 'Eating Out', 'Non-Essential', 'Restaurants and food delivery'),
((SELECT user_id FROM users WHERE email='__legacy__'), 'Subscriptions', 'Non-Essential', 'Online subscriptions'),
((SELECT user_id FROM users WHERE email='__legacy__'), 'Other', 'Non-Essential', 'Miscellaneous expenses');