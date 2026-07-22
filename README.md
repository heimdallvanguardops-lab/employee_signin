# Employee Sign-In Portal

A Flask web app with employee authentication and sign-in logging to MySQL.

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
flask init-db

# Run locally
flask run
```

Visit `http://127.0.0.1:5000`

---

## Deploy to Railway

### 1. Create a GitHub Repository

```bash
cd C:\Users\drtho\Desktop\employee_signin
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/employee_signin.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your actual GitHub username.

### 2. Deploy on Railway

1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click **New Project** → **Deploy from GitHub repo**
4. Select your `employee_signin` repository
5. Railway will auto-detect it's a Python Flask app

### 3. Add MySQL Database

In your Railway dashboard:
1. Click **New** (in your project)
2. Select **MySQL**
3. Wait for it to provision (~30 seconds)
4. Copy the connection string (Railway shows it in the MySQL plugin panel)

### 4. Update Environment Variables

In Railway dashboard, go to **Variables** and add:

```
DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@HOST:PORT/DATABASE
SECRET_KEY=your-secret-key-here
FLASK_ENV=production
```

(Railway auto-provides MySQL credentials; just copy from the MySQL service panel)

### 5. Deploy

Click **Deploy** — Railway will automatically:
- Install `requirements.txt`
- Run `Procfile` to start the Flask app
- Expose it on a public URL

Done! Your app is live with MySQL.

---

## Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `DATABASE_URL` | MySQL connection string | `mysql+pymysql://root:pass@host:3306/db` |
| `SECRET_KEY` | Flask session encryption | Any random string |
| `FLASK_ENV` | Production/dev mode | `production` |

---

## Testing Sign-Ins

Once deployed:

1. Create test employees in the Railway console or add a `/register` route
2. Test sign-in at `https://your-railway-app.railway.app/signin`
3. Check sign-in logs in the database

---

## Database Schema

### Employees Table
```sql
CREATE TABLE employee (
  id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(150) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Sign-In Logs Table
```sql
CREATE TABLE sign_in_log (
  id INT PRIMARY KEY AUTO_INCREMENT,
  employee_id INT NOT NULL,
  signed_in_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (employee_id) REFERENCES employee(id)
);
```

---

## Support

- [Railway Docs](https://docs.railway.app)
- [Flask Docs](https://flask.palletsprojects.com)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org)
