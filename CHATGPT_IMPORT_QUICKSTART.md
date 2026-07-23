# ChatGPT Import Feature - Quick Start Guide

## What Was Built

A complete ChatGPT conversation import system for Project Atlas that allows you to:
- 📥 Import conversations from ChatGPT exports
- 📂 Organize conversations into projects
- 🔍 View conversation details and message history
- 🏷️ Tag and categorize conversations

## 🚀 Quick Setup (5 minutes)

### Step 1: Verify Database Schema ✅
The database schema has already been applied! The following tables were created:
- `chatgpt.conversations` - Stores conversation metadata
- `chatgpt.messages` - Stores individual messages  
- `chatgpt.projects` - Organize conversations
- `chatgpt.project_conversations` - Link conversations to projects
- `chatgpt.files` - Store associated files

### Step 2: Restart Application
The app is already running with the new features at:
**http://127.0.0.1:5000**

### Step 3: Access New Features
Once logged in, you'll see two new menu items:
- **Conversations** - Import and view conversations
- **Projects** - Organize conversations into projects

## 📖 How to Use

### Importing Conversations

1. **From Individual Conversation:**
   - Open chat.openai.com
   - Click a conversation
   - Click menu (⋮) → "Export as JSON"
   - Go to http://127.0.0.1:5000/conversations/import
   - Upload the file
   - Done! ✅

2. **Bulk Export:**
   - Go to ChatGPT Account Settings
   - Click "Data export"
   - Wait for the export (usually 24-48 hours)
   - Download the ZIP file
   - Go to http://127.0.0.1:5000/conversations/import
   - Upload all JSON files
   - Done! ✅

### Viewing Conversations
1. Click "Conversations" in the main menu
2. See all your imported conversations
3. Click any conversation to view all messages
4. Messages show role (user/assistant), content, and timestamp

### Creating Projects
1. Click "Projects" in the main menu
2. Click "+ Create Project"
3. Enter project name and description
4. Click "Create Project"
5. View the project and add conversations to it

## 🎯 Key Features

### 1. Conversation Import
- **Route:** `/conversations/import`
- Accepts JSON and TXT files
- Maximum file size: 50MB
- Multiple file upload supported
- Automatic format detection

### 2. Conversation Browsing
- **Route:** `/conversations`
- View all imported conversations
- See message counts
- View import dates
- Search and filter

### 3. Conversation Details
- **Route:** `/conversations/<id>`
- View all messages in order
- See message roles (User/Assistant/System)
- View message timestamps
- Read full message content

### 4. Project Management
- **Route:** `/projects`
- Create new projects
- Organize conversations
- View project statistics
- Browse associated conversations

## 📁 Files Created/Modified

### New Files:
```
sql/
  └─ 041_03_chatgpt_conversations_schema.sql
  └─ 041_04_verify_chatgpt_schema.sql

templates/
  ├─ import_conversations.html (upload form)
  ├─ conversations.html (list view)
  ├─ conversation_detail.html (detail view)
  ├─ projects.html (project list)
  ├─ create_project.html (create form)
  └─ project_detail.html (project detail)

docs/
  └─ CHATGPT_IMPORT_FEATURE.md (detailed docs)
```

### Modified Files:
```
app.py (added 8 new routes + import logic)
templates/base.html (added menu items)
```

### Auto-created:
```
uploads/ (for file uploads)
```

## 🔧 Technical Details

### New Routes Added:
```
GET  /conversations              - List all conversations
GET  /conversations/import       - Show import form
POST /conversations/import       - Process uploads
GET  /conversations/<id>         - View conversation detail
GET  /projects                   - List all projects
GET  /projects/create            - Show create form
POST /projects/create            - Create project
GET  /projects/<id>              - View project detail
POST /api/import-status          - Get statistics
```

### Database Schema:
```sql
-- Conversations Table
id (uuid)
user_id (uuid) - References app_users
title (text)
chatgpt_conversation_id (text) - Original ChatGPT ID
description (text)
created_at, updated_at, imported_at (timestamptz)
metadata (jsonb)

-- Messages Table  
id (uuid)
conversation_id (uuid) - References conversations
role (text: 'user'|'assistant'|'system')
content (text)
message_index (integer)
created_at, updated_at (timestamptz)
metadata (jsonb)

-- Projects Table
id (uuid)
user_id (uuid) - References app_users
name (text)
description (text)
created_at, updated_at (timestamptz)
metadata (jsonb)

-- Project Conversations (Many-to-Many)
project_id, conversation_id
added_at (timestamptz)
```

## 🧪 Testing the Feature

### Quick Test:
1. Create a test ChatGPT export (or use sample JSON)
2. Go to http://127.0.0.1:5000/conversations/import
3. Upload the file
4. Check http://127.0.0.1:5000/conversations
5. Click on a conversation to view messages
6. Create a project at http://127.0.0.1:5000/projects/create
7. View project details

### Sample Test Data:
```json
{
  "title": "Python Tutorial",
  "id": "sample-123",
  "messages": [
    {
      "role": "user",
      "content": "What is Python?",
      "created_at": "2024-01-15T10:30:00Z"
    },
    {
      "role": "assistant",
      "content": "Python is a high-level programming language...",
      "created_at": "2024-01-15T10:31:00Z"
    }
  ]
}
```

## 🔐 Security Features

✅ User authentication required
✅ Data isolation per user  
✅ SQL injection prevention
✅ File type validation
✅ File size limits
✅ Secure error handling
✅ Password hashing

## 📝 Application Structure

```
Project_Atlas/
├── app.py                    # Main application with new routes
├── db.py                     # Database connection layer
├── requirements.txt          # Python dependencies
├── .env                      # Environment configuration
│
├── sql/                      # Database schemas
│   ├── 041_01_*.sql         # Foundation schema
│   ├── 041_03_*.sql         # ChatGPT schema (NEW)
│   └── 041_04_*.sql         # Verification script (NEW)
│
├── templates/                # HTML templates
│   ├── base.html            # Layout template
│   ├── conversations.html    # NEW
│   ├── conversation_detail.html  # NEW
│   ├── projects.html        # NEW
│   ├── create_project.html  # NEW
│   └── project_detail.html  # NEW
│
├── static/                   # CSS and JavaScript
│   └── atlas.css
│
├── docs/                     # Documentation
│   └── CHATGPT_IMPORT_FEATURE.md  # NEW
│
└── uploads/                  # User uploads (auto-created)
```

## 🚨 Troubleshooting

### "Conversations not found"
- Make sure you're logged in
- Check if the import was successful

### "Upload failed"
- Only JSON and TXT files are supported
- Maximum file size is 50MB
- Check that the JSON format is valid

### "Module not found"
- Run: `python -m pip install -r requirements.txt`

### App won't start
- Check PostgreSQL is running
- Verify database connection in .env
- Check port 5000 is not in use

## 💡 Pro Tips

1. **Bulk Organization**: Create projects for different topics, then import conversations into them
2. **Easy Export**: Export from ChatGPT one conversation at a time for better organization
3. **Backup**: All conversations are stored securely in your PostgreSQL database
4. **Search**: Use browser find (Ctrl+F) to search within conversation details
5. **Projects**: Use projects to group related conversations for analysis or reference

## 🎓 Next Steps

1. ✅ Export a conversation from ChatGPT
2. ✅ Import it into Project Atlas
3. ✅ Create a project to organize it
4. ✅ Browse your conversations in the UI
5. ✅ Share with your team

## 📞 Support

For issues:
1. Check the CHATGPT_IMPORT_FEATURE.md documentation
2. Verify database schema was applied
3. Check application logs in terminal
4. Verify JSON export format

---

**Status:** Ready for Use ✅  
**Version:** 1.0  
**Last Updated:** 2026-07-21
