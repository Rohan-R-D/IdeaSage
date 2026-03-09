# Recommendation System - Quick API Reference

## Endpoints Overview

### 1. GET /api/recommendations
**Get all personalized recommendations for a user**

```
GET /api/recommendations?email=user@example.com
```

**Query Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| email | string | YES | User's email address |

**Response (Success):**
```json
{
  "status": "success",
  "personalized": [
    {
      "id": 1,
      "title": "Machine Learning Chatbot",
      "domain": "Machine Learning",
      "tags": ["python", "nlp", "transformer"],
      "views": 156,
      "summary": "Build an AI chatbot using modern NLP...",
      "created_at": "2026-03-04T10:30:00"
    }
  ],
  "trending": [
    {
      "id": 5,
      "title": "Real-time Chat Application",
      "domain": "Web Development",
      "tags": ["nodejs", "websocket", "react"],
      "views": 342,
      "summary": "Create a real-time messaging app...",
      "created_at": "2026-03-01T14:20:00"
    }
  ],
  "similar_to_recent": [
    {
      "id": 8,
      "title": "Computer Vision Pipeline",
      "domain": "Machine Learning",
      "tags": ["python", "opencv", "deep-learning"],
      "views": 89,
      "summary": "Build an image processing system...",
      "created_at": "2026-02-28T09:15:00"
    }
  ]
}
```

**Response (Error):**
```json
{
  "error": "email parameter required"
}
```

**Status Codes:**
| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Missing/invalid email parameter |
| 500 | Server error |

---

### 2. POST /api/record-interaction
**Record user interaction with a project**

```
POST /api/record-interaction
Content-Type: application/json

{
  "email": "user@example.com",
  "project_id": 5,
  "interaction_type": "save"
}
```

**Request Body:**
| Field | Type | Required | Values | Notes |
|-------|------|----------|--------|-------|
| email | string | YES | - | User's email |
| project_id | integer | YES | > 0 | ID from projects table |
| interaction_type | string | YES | `search`, `click`, `save` | Type of interaction |

**Save Request Example:**
```json
{
  "email": "john@example.com",
  "project_id": 42,
  "interaction_type": "save"
}
```

**Click Request Example:**
```json
{
  "email": "john@example.com",
  "project_id": 42,
  "interaction_type": "click"
}
```

**Response (Success):**
```json
{
  "status": "success",
  "message": "Interaction recorded"
}
```

**Response (Error):**
```json
{
  "error": "Missing required fields"
}
```

**Status Codes:**
| Code | Meaning |
|------|---------|
| 200 | Interaction recorded |
| 400 | Missing/invalid fields |
| 500 | Server error |

---

## Interaction Types & Scoring

| Type | Points | When to Use | Example |
|------|--------|------------|---------|
| `search` | +2 | User viewed project | User opens project list |
| `click` | +1 | User clicked details | User clicked "View More" |
| `save` | +3 | User bookmarked | User clicked "Save" button |

**Score System:**
- Points are added to the **domain's** user preference score
- Higher scores = stronger interest in that domain
- Recommendations prioritize user's highest-scoring domains

---

## Frontend Integration Examples

### React Example:
```javascript
const [recommendations, setRecommendations] = useState(null);
const userEmail = getUserEmail(); // from session

// Fetch recommendations on mount
useEffect(() => {
  fetch(`/api/recommendations?email=${userEmail}`)
    .then(r => r.json())
    .then(data => setRecommendations(data));
}, [userEmail]);

// Record when user saves
const handleSave = (projectId) => {
  fetch('/api/record-interaction', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      email: userEmail,
      project_id: projectId,
      interaction_type: 'save'
    })
  })
  .then(r => r.json())
  .then(data => console.log('Saved:', data));
};

// Display recommendations
return (
  <div>
    <h2>For You</h2>
    {recommendations?.personalized.map(p => (
      <ProjectCard key={p.id} project={p} onSave={handleSave} />
    ))}
    
    <h2>Trending Now</h2>
    {recommendations?.trending.map(p => (
      <ProjectCard key={p.id} project={p} onSave={handleSave} />
    ))}
  </div>
);
```

### Vanilla JavaScript:
```javascript
const userEmail = 'user@example.com';

// Get all recommendations
async function loadRecommendations() {
  const response = await fetch(`/api/recommendations?email=${userEmail}`);
  const data = await response.json();
  
  console.log('Personalized:', data.personalized);
  console.log('Trending:', data.trending);
  console.log('Similar:', data.similar_to_recent);
  
  // Render to DOM...
}

// Record a save interaction
async function saveProject(projectId) {
  const response = await fetch('/api/record-interaction', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      email: userEmail,
      project_id: projectId,
      interaction_type: 'save'
    })
  });
  const result = await response.json();
  console.log('Result:', result.message);
}
```

---

## Common Scenarios

### Scenario 1: User Saves a Project
```javascript
// 1. User clicks "Save" button
// 2. Call API to record interaction
await fetch('/api/record-interaction', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: userEmail,
    project_id: 5,
    interaction_type: 'save'  // +3 points to project's domain
  })
});

// 3. System automatically:
//    - Records interaction
//    - Updates user_preferences for that domain (+3 score)
//    - Increments project views
```

### Scenario 2: Display Recommendations on Dashboard
```javascript
// 1. User loads profile/dashboard
// 2. Fetch their recommendations
const recs = await fetch(`/api/recommendations?email=${email}`)
  .then(r => r.json());

// 3. Display three sections:
//    - "Recommended For You" (recs.personalized)
//    - "Trending Now" (recs.trending)
//    - "Similar to Your Interests" (recs.similar_to_recent)

// 4. When user clicks a recommendation:
record interaction → system learns → next recommendations improve
```

---

## Error Handling

### Missing Email Parameter:
```
GET /api/recommendations
→ 400: {"error": "email parameter required"}
```

### Invalid Interaction Type:
```
POST /api/record-interaction
{
  "email": "user@example.com",
  "project_id": 5,
  "interaction_type": "invalid"
}
→ 400: {"error": "Invalid interaction_type"}
```

### Server Error:
```
→ 500: {"error": "Failed to fetch recommendations"}
```

---

## Performance Notes

- **Typical Response Time:** 50-100ms
- **Caching:** Not implemented (real-time)
- **Rate Limiting:** Optional - recommend adding for production
- **Max Results:** Default 5, configurable per endpoint

---

## Database Behind the Scenes

When you call the API:

```
GET /api/recommendations?email=john@example.com

↓ Fetches:
- user_preferences (john's domain scores)
- projects (matching domains)
- project_interactions (for trending calculation)

↓ Calculates:
- Personalized: domain match + tag similarity + trending
- Trending: views*0.5 + saves*0.3 + clicks*0.2
- Similar: tag overlap with john's recent project

↓ Returns:
- Top 5 of each category
```

---

## Tips for Best Results

1. **Record All Interactions** - Every click/save improves recommendations
2. **Use Descriptive Tags** - Better tags = better matching
3. **Keep Domains Consistent** - Let system learn patterns
4. **Monitor Trending** - Shows what's popular now
5. **Similar to Recent** - Great for "explore more" features

---

**Last Updated:** March 4, 2026
**Version:** 1.0
