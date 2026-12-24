USE expense_intelligence;

CREATE INDEX idx_expenses_date ON expenses(expense_date);
CREATE INDEX idx_expenses_category ON expenses(category_id);
CREATE INDEX idx_expenses_date_category ON expenses(expense_date, category_id);
CREATE INDEX idx_income_date ON income(income_date);

ALTER TABLE categories
    ADD UNIQUE INDEX uq_categories_name (category_name);
