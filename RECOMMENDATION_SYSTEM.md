# SmartSage Personalized Recommendation System

## Overview

The recommendation system intelligently suggests projects to users based on their browsing history, interests, and engagement patterns. It provides three types of recommendations:

1. **Personalized Recommendations** - Tailored to user's past interests
2. **Trending Projects** - Popular projects based on engagement metrics
3. **Similar to Recent** - Projects similar to user's last search

---

## Database Schema

### New Tables

#### `user_preferences`
Tracks user interest scores by domain.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PRIMARY KEY | |
| user_email | TEXT UNIQUE | User's email |
| domain | TEXT | Project domain (e.g., ML, Web Dev) |
| score | INTEGER | Interest score (higher = more interested) |
| last_updated | DATETIME | Last update timestamp |

#### `project_interactions`
Records all user interactions with projects.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PRIMARY KEY | |
| user_email | TEXT | User's email |
| project_id | INTEGER FK | Foreign key to projects |
| interaction_type | TEXT | `search`, `click`, or `save` |
| created_at | DATETIME | When interaction occurred |

### Enhanced Tables

#### `projects` (additions)
| Column | Type | Description |
|--------|------|-------------|
| domain | TEXT | Project's primary domain |
| tags | TEXT | JSON array of project tags |
| views | INTEGER | Total view count |

---

## Scoring System

### User Interest Scores
Interactions award points to user's domain interest:

```
search  → +2 points
click   → +1 point
save    → +3 points
```

When a user interacts with a project, the domain's score is automatically incremented.

### Trending Score Formula
Global trending ranking combines engagement metrics:

```
trending_score = (views × 0.5) + (saves × 0.3) + (clicks × 0.2)
```

---

## Recommendation Algorithm

### 1. Personalized Recommendations

**Process:**
1. Fetch user's top 3 interested domains from `user_preferences`
2. For each domain, get related projects from `projects` table
3. Rank candidates by:
   - Domain match score (50% weight)
   - Tag similarity with user's recent projects (30% weight)
   - Trending boost from views (20% weight)
4. Return top 5 highest scoring projects

### 2. Trending Projects

**Process:**
1. Calculate trending score for all projects
2. Sort by trending score descending
3. Return top 5 globally trending projects

### 3. Similar to Recent

**Process:**
1. Fetch user's most recent project/search
2. Extract domain and tags from that project
3. Find other projects in same domain
4. Rank by tag similarity to recent project
5. Return top 5 most similar projects

---

## API Endpoints

### 1. Get All Recommendations

**Endpoint:** `GET /api/recommendations`

**Query Parameters:**
```
email=user@example.com (required)
```

**Response:**
```json
{
  "status": "success",
  "personalized": [
    {
      "id": 1,
      "title": "Machine Learning Model",
      "domain": "Machine Learning",
      "tags": ["python", "sklearn", "neural-networks"],
      "views": 42,
      "summary": "Build a predictive model...",
      "created_at": "2026-03-04T10:30:00"
    }
  ],
  "trending": [
    {...},
  ],
  "similar_to_recent": [
    {...}
  ]
}
```

### 2. Record User Interaction

**Endpoint:** `POST /api/record-interaction`

**Request Body:**
```json
{
  "email": "user@example.com",
  "project_id": 5,
  "interaction_type": "save"
}
```

**Interaction Types:**
- `search` - User found/viewed the project
- `click` - User clicked for details
- `save` - User saved/bookmarked the project

**Response:**
```json
{
  "status": "success",
  "message": "Interaction recorded"
}
```

---

## Code Structure

### Database Configuration
All database connections are created via a context manager in `database/db.py`. This helper
applies several PRAGMA directives on every new connection to boost concurrency and data safety,
including WAL journal mode, `foreign_keys=ON`, `synchronous=NORMAL`, and optimized cache/temp
settings.


### `services/recommendation_service.py`

Core recommendation logic:

```python
# Main functions
get_personalized_recommendations(user_email, limit=5)
get_trending_recommendations(limit=5)
get_similar_to_recent(user_email, limit=5)

# Helper functions
calculate_tag_similarity(tags1, tags2)
parse_project_tags(tags_json)
format_project_for_response(project)
record_project_interaction(user_email, project_id, interaction_type)
```

### `database/db.py`

Database functions:

```python
# User preference management
record_interaction(user_email, project_id, interaction_type)
update_user_preference(user_email, domain, score_increment)
get_user_top_domains(user_email, limit=3)

# Project queries
get_user_recent_project(user_email)
get_projects_by_domain_and_tags(domain, tags_json, limit=10)
get_trending_projects(limit=5)
increment_project_views(project_id)
get_all_projects_paginated(limit=20, offset=0)
```

---

## Usage Examples

### Frontend Integration

```javascript
// Fetch recommendations after user logs in
fetch('/api/recommendations?email=user@example.com')
  .then(res => res.json())
  .then(data => {
    displayPersonalized(data.personalized);
    displayTrending(data.trending);
    displaySimilar(data.similar_to_recent);
  });

// Record when user saves a project
fetch('/api/record-interaction', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'user@example.com',
    project_id: 5,
    interaction_type: 'save'
  })
});
```

### Backend Usage

```python
from services.recommendation_service import (
    get_personalized_recommendations,
    get_trending_recommendations
)

# Get recommendations for a user
personalized = get_personalized_recommendations('user@example.com', limit=5)
trending = get_trending_recommendations(limit=5)
```

---

## Key Features

✅ **Automatic Preference Learning** - System learns from user interactions  
✅ **Smart Tag Matching** - Finds projects with overlapping skills/topics  
✅ **Real-time Trending** - Projects ranked by current engagement  
✅ **Modular Design** - Easy to extend with new recommendation strategies  
✅ **Efficient Queries** - Optimized database queries for performance  
✅ **JSON-Ready API** - Clean REST API for frontend integration  

---

## Performance Considerations

- **Indexing**: Consider adding indexes on `user_preferences(user_email, domain)` and `project_interactions(user_email)`
- **Caching**: Cache trending projects periodically (updates hourly)
- **Pagination**: Large result sets can be paginated in `get_all_projects_paginated()`
- **Query Limits**: All queries have default limits to prevent slow responses

---

## Future Enhancements

1. **Collaborative Filtering** - Recommend based on similar users' preferences
2. **Content-Based Filtering** - Deeper analysis of project descriptions
3. **Diversity** - Ensure recommendations across different domains
4. **Recency Boost** - Weight newer projects higher
5. **User Feedback Loop** - Allow users to rate recommendations
6. **A/B Testing** - Test different recommendation strategies

---

## Testing

Run recommendation tests:

```bash
pytest tests/test_recommendation_service.py -q
```

Run all tests:

```bash
pytest tests/ -q
```

---

## Notes

- The `tags` field in projects table stores JSON array (string representation)
- All timestamps use SQLite's `CURRENT_TIMESTAMP`
- User interactions are immutable (not updated, only appended)
- Recommendations are generated on-demand (no pre-computation)
