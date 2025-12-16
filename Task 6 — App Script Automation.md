# Task 6: Google App Script Automation

- **App Script Link:** https://script.google.com/u/0/home/projects/1DKQlI2WU6B0QxJYjWH6JD4iqvA7vWetT4mn-sWg8yeaNlFTzqC_t4MHS/edit
- **Google sheet Link :** https://docs.google.com/spreadsheets/d/18u0aDferALtUDkcSlWDcRcOUoiPug8UtV-P2HOBj8XM/edit?usp=sharing

- **Architecture:** Hybrid Microservices (Google Sheets Frontend → Python/FastAPI Backend → NeonDB)

### 🏗 Technical Implementation
I decoupled the database logic into a robust Python backend deployed on Vercel to ensure reliability and bypass Google Apps Script's JDBC limitations.

**Features Implemented:**
1.  **Automated Trigger:** Configured an Installable Trigger (`On Change`) to execute logic automatically when new rows are added.
2.  **Validation:** Pre-validates data (Email/Phone) in the Sheet before sending API requests.
3.  **Alerts:**
    - **Invalid Data:** Highlights row **Red** and sends an **Email Alert** to the admin.
    - **Success:** Highlights row **Green** and updates status to "✅ Synced".
4.  **Utilities:** Added a custom menu (`System Admin`) for manual sync and JSON export.

### 🔄 Workflow
1.  **Trigger:** User adds a row → `onRowAdded` fires.
2.  **Validate:** Script checks email/phone format.
3.  **Sync:** Script sends JSON payload via `POST` to the Vercel API.
4.  **DB Action:** Backend performs an Upsert (`INSERT ... ON CONFLICT`) into NeonDB.

### 📸 Screenshots
![alt text](./md-images/t6ss1.png)

## Email: 
![alt text](./md-images/t6ss2.png)