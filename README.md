# SpendWise — Personal Expense Intelligence System

**Understand your spending. Plan your essentials. Save more money.**

## About the Project

SpendWise is a Personal Expense Intelligence System designed to help users manage their monthly finances, understand spending habits, estimate the money required for essential living expenses, and identify opportunities to reduce unnecessary spending.

Unlike a basic expense tracker that only records transactions, this project aims to transform financial records into meaningful insights that help users make better spending and saving decisions.

The project is being developed incrementally, with new features and technologies added as development progresses.

## Local Setup

Install the dependencies with `pip install -r requirements.txt`, then make sure your MySQL server is running and the `expense_intelligence` database is available. The backend connects to `localhost:3306` by default. Configure a different server or credentials with the `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, and `MYSQL_DATABASE` environment variables.

For example, in PowerShell, set the password for the current terminal session and start the CLI from the project directory:

```powershell
$env:MYSQL_PASSWORD = "your-mysql-password"
python -m backend.main
```

Start the web dashboard from the project directory with:

```powershell
$env:MYSQL_PASSWORD = "your-mysql-password"
python -m frontend.app
```

Then open `http://127.0.0.1:5000`. The frontend uses server-rendered HTML and CSS forms for expense and income entry, monthly summaries, and expense editing/deletion. Keep the web server bound to localhost unless you add production-grade authentication and deployment protections.

Create the database and tables before starting the CLI. From the project directory, run the SQL scripts in order:

```powershell
mysql -u root -p < database\01_create_database.sql
mysql -u root -p < database\02_create_tables.sql
mysql -u root -p < database\03_insert_categories.sql
mysql -u root -p < database\04_sample_data.sql
```

For an existing database, add the password reset table:

```powershell
mysql -u root -p < database\09_password_reset_tokens.sql
```

You can omit `04_sample_data.sql` if you do not want sample records.

Do not store database passwords in source files. If a password previously committed or shared in source is real, rotate it and use the environment variable instead.

## Email/OTP Setup

For Gmail SMTP, set these environment variables in the local process or deployment platform (for example, Railway):

| Variable | Example |
|---|---|
| `SMTP_HOST` | `smtp.gmail.com` |
| `SMTP_PORT` | `587` |
| `SMTP_USE_TLS` | `true` |
| `SMTP_USERNAME` | your full Gmail address |
| `SMTP_PASSWORD` | a Gmail App Password (not your normal Gmail password) |
| `SMTP_FROM` | your full Gmail address |

Create the App Password from the Google Account's Security/App passwords page; two-factor authentication must be enabled. If `SMTP_HOST` is not set, the application prints the OTP locally and does not send email. Check server logs for `[EMAIL NOT SENT]` and add/set the variables above. Also check Gmail Spam and the sender/account security alerts.

### SendGrid HTTPS delivery

Railway networks may block outbound SMTP ports. As an alternative, configure SendGrid's HTTPS Mail Send API:

| Variable | Purpose |
|---|---|
| `SENDGRID_API_KEY` | SendGrid API key with Mail Send permission |
| `SENDGRID_FROM` | Verified SendGrid sender email |

Verify the sender in SendGrid before sending mail. Store the API key only in Railway variables or another secret manager; never commit it to GitHub or documentation. If `SENDGRID_API_KEY` is set, SpendWise uses the SendGrid HTTPS API for OTP and password-reset emails. SMTP variables remain optional fallbacks.

## Android/PWA Installation

SpendWise is installable as an Android PWA:

1. Deploy the app to an HTTPS URL (Railway or another HTTPS host), or open it on `http://localhost` from the Android device's browser where supported.
2. Open the app URL in Chrome on Android.
3. Choose **Install app** from Chrome's menu, or use the **Install SpendWise** button shown by the app.
4. The installed app opens in standalone mode.

Chrome generally requires HTTPS for PWA installation (localhost is treated as secure). A plain `http://<computer-IP>:5000` address normally cannot be installed as a PWA. For local LAN use, an HTTPS reverse proxy or HTTPS tunnel is required. PWA installation is supported in Chromium-based browsers; Safari on iOS has a separate Add to Home Screen flow.

The in-app **Get mobile app** page provides installation instructions and a link back to the website. The installed PWA stores its app shell and static assets on the device; SpendWise financial records remain in the configured server/database and are not currently a full offline mobile database.

## Delivery and attribution

Frontend implementation, PWA/mobile app preparation, password-reset work, GitHub repository updates, and Railway web deployment described in this session were completed using Copilot SDK in VS Code. The live Railway deployment is available at https://spendwise-production-3ab5b549.up.railway.app . No native Android APK is currently built or hosted; mobile installation is through the PWA flow.

## Project Objectives

- Record and organize daily expenses.
- Track income and calculate remaining money.
- Analyze monthly spending patterns.
- Compare expenses across different months.
- Separate essential expenses from non-essential spending.
- Estimate the minimum amount needed for essential living costs in the next month.
- Identify categories where spending could potentially be reduced.
- Calculate potential savings from changes in spending habits.
- Help users plan budgets and improve financial awareness.

## Planned Features

### 1. Expense Management
- Record expenses with amount, category, date, payment method, and purpose.
- View and organize transaction history.
- Retrieve historical expense records.

### 2. Income Management
- Record income from different sources.
- Calculate the difference between income and expenses.
- Track remaining money throughout the month.

### 3. Expense Analytics
- Calculate total and average spending.
- Analyze category-wise expenses.
- Compare essential and non-essential spending.
- Identify high-spending categories.
- Compare current and previous months.

### 4. Essential Living Budget
- Estimate expected essential expenses for the next month.
- Account for recurring expenses and historical spending.
- Include a configurable safety buffer.
- Provide a practical estimate of the money needed for essential costs.

### 5. Savings Recommendations
- Identify categories with potentially reducible spending.
- Highlight significant increases in spending.
- Estimate possible savings from spending reductions.
- Explore alternative budgets using a what-if savings simulator.

### 6. Interactive Web Interface
- Mobile-friendly expense-entry forms.
- Financial overview dashboard.
- Transaction history and monthly reports.
- Budget planning interface.
- Personalized savings recommendations.

*These features are planned and will be implemented and documented as development progresses.*

## Technology Stack

The project will evolve as new requirements arise. The initial technology plan includes:

|
