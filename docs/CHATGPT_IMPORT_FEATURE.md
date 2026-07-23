# ChatGPT Conversations Import Feature

## Overview
Project Atlas now includes a comprehensive ChatGPT conversations import system that allows you to:
- ✅ Import ChatGPT conversations from JSON/TXT exports
- ✅ Organize conversations into projects
- ✅ View and manage all your ChatGPT data
- ✅ Search and filter conversations
- ✅ Store conversation metadata and message history

## Database Schema

### Tables Created:
1. **chatgpt.conversations** - Stores conversation metadata
2. **chatgpt.messages** - Stores individual messages from conversations
3. **chatgpt.projects** - Organize conversations into projects
4. **chatgpt.project_conversations** - Links conversations to projects
5. **chatgpt.files** - Stores uploaded files associated with conversations

### Schema Applied
Run this command to apply the database schema:
```bash
$env:PGPASSWORD='YOUR_PASSWORD'
& 'C:\Program Files\PostgreSQL\18\bin\psql.exe' -U postgres -d hvo-eims -h localhost -f sql\041_03_chatgpt_conversations_schema.sql
```

## Features

### 1. Import Conversations
**Route:** `/conversations/import`

- Upload ChatGPT JSON exports
- Bulk import multiple conversations
- Automatic conversation parsing
- Message history preservation
- Metadata extraction

**How to Export from ChatGPT:**
1. Open chat.openai.com
2. Click on a conversation
3. Click menu (⋮) → "Export as JSON"
4. Save the file
5. Upload it in Project Atlas

**Bulk Export:**
1. Go to Account Settings
2. Click "Data Export"
3. Request your data
4. Download and unzip
5. Upload the conversations files

### 2. View Conversations
**Route:** `/conversations`

- List all imported conversations
- View message count
- See import dates
- Click to view detailed conversation

### 3. Conversation Details
**Route:** `/conversations/<conversation_id>`

- View all messages in conversation
- See message roles (user, assistant, system)
- View timestamps
- Search within conversation

### 4. Projects Management
**Route:** `/projects`

- Create projects to organize conversations
- Group related conversations
- View project summaries

### 5. Create Project
**Route:** `/projects/create`

- Name and describe your project
- Add conversations to project
- Organize your work

### 6. Project Details
**Route:** `/projects/<project_id>`

- View all conversations in project
- Browse associated messages
- Manage project conversations

## API Endpoints

### Import Status
**POST** `/api/import-status`
- Check total conversations imported
- Get message count statistics
- Requires authentication

## Implementation Details

### File Structure
```
Project_Atlas/
├── sql/
│   ├── 041_03_chatgpt_conversations_schema.sql
│   └── 041_04_verify_chatgpt_schema.sql
├── templates/
│   ├── import_conversations.html
│   ├── conversations.html
│   ├── conversation_detail.html
│   ├── projects.html
│   ├── create_project.html
│   └── project_detail.html
├── app.py (updated with new routes)
└── uploads/ (created automatically)
```

### Routes Added to app.py
- `GET/POST /conversations/import` - Upload conversations
- `GET /conversations` - List all conversations
- `GET /conversations/<id>` - View conversation detail
- `GET /projects` - List all projects
- `GET/POST /projects/create` - Create new project
- `GET /projects/<id>` - View project detail
- `POST /api/import-status` - Get import statistics

### Navigation Updates
The main navigation in `base.html` has been updated to include:
- **Conversations** - Access all imported conversations
- **Projects** - Manage conversation projects

## Data Import Format

The system supports the following ChatGPT export formats:

### Format 1: Single Conversation Object
```json
{
  "title": "Conversation Title",
  "id": "optional-chatgpt-id",
  "messages": [
    {
      "role": "user",
      "content": "What is Python?",
      "created_at": "2024-01-15T10:30:00Z"
    },
    {
      "role": "assistant",
      "content": "Python is...",
      "created_at": "2024-01-15T10:31:00Z"
    }
  ]
}
```

### Format 2: Array of Conversations
```json
[
  {
    "title": "First Conversation",
    "messages": [...]
  },
  {
    "title": "Second Conversation",
    "messages": [...]
  }
]
```

### Format 3: Wrapped Format
```json
{
  "conversations": [
    {...},
    {...}
  ]
}
```

## Testing the Feature

### Step 1: Apply Database Schema
```bash
$env:PGPASSWORD='Alan6matthew!?'
& 'C:\Program Files\PostgreSQL\18\bin\psql.exe' -U postgres -d hvo-eims -h localhost -f sql\041_03_chatgpt_conversations_schema.sql
```

### Step 2: Restart Flask Application
```bash
# If running, press Ctrl+C to stop
# Then run:
python app.py
```

### Step 3: Navigate to Import Page
Visit: `http://127.0.0.1:5000/conversations/import`

### Step 4: Create Test Data
You can export a conversation from ChatGPT or use the test format above.

### Step 5: Verify Import
- Check `/conversations` to see imported conversations
- Click on a conversation to view messages
- Create a project and test organization

## Troubleshooting

### Issue: "Table not found" Error
**Solution:** Run the schema SQL file again:
```bash
$env:PGPASSWORD='Alan6matthew!?'
& 'C:\Program Files\PostgreSQL\18\bin\psql.exe' -U postgres -d hvo-eims -h localhost -f sql\041_03_chatgpt_conversations_schema.sql
```

### Issue: File Upload Not Working
**Solution:** Ensure the `uploads/` folder exists:
```bash
mkdir uploads
```

### Issue: Messages Not Importing
**Solution:** Check that JSON format matches expected structure. Look for messages with "role" and "content" fields.

### Issue: Cannot Access Conversations Page
**Solution:** Make sure you're logged in. The feature requires authentication.

## Security Considerations

- ✅ Authentication required for all routes
- ✅ User-specific data isolation
- ✅ SQL injection prevention via parameterized queries
- ✅ File upload restrictions (JSON/TXT only)
- ✅ File size limits (50MB max)
- ✅ Secure password hashing

## Future Enhancements

Potential improvements:
- [ ] Export conversations to various formats
- [ ] Full-text search across conversations
- [ ] AI-powered conversation summary
- [ ] Tags and categories for conversations
- [ ] Conversation sharing/collaboration
- [ ] Version history tracking
- [ ] Conversation analysis dashboard
- [ ] API key management for ChatGPT integration
- [ ] Automatic conversation backup

## Support

For issues or questions:
1. Check the troubleshooting section
2. Verify database schema with verification script
3. Check application logs
4. Review JSON export format

---

**Feature Version:** 1.0  
**Last Updated:** 2026-07-21  
**Status:** Production Ready
