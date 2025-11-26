# Smart Task Analyzer

Intelligently scores and prioritizes tasks based on urgency, importance, effort, and dependencies.

## Setup Instructions

1. Install dependencies: `pip install -r requirements.txt`
2. Run migrations: `python manage.py migrate`
3. Start server: `python manage.py runserver`
4. Open `frontend/index.html` in browser

## Algorithm Explanation

The Smart Task Analyzer uses a multi-factor scoring algorithm that considers four key dimensions:

### 1. Urgency Score (0.0 - 1.5)
- **Past due tasks**: Score > 1.0 (with penalty increasing by 0.1 per day, capped at 1.5)
- **Due today**: Score = 1.0
- **Due within 3 days**: Score = 0.8
- **Due within 1 week**: Score = 0.6
- **Due within 2 weeks**: Score = 0.4
- **Beyond 2 weeks**: Diminishing score based on distance

### 2. Importance Score (0.1 - 1.0)
- Direct normalization of user-provided importance rating (1-10 scale)
- Higher importance = higher priority

### 3. Effort Score (0.2 - 1.0)
- Favors "quick wins" - tasks with lower effort requirements
- **≤ 1 hour**: Score = 1.0
- **≤ 4 hours**: Score = 0.8
- **≤ 8 hours**: Score = 0.6
- **≤ 16 hours**: Score = 0.4
- **> 16 hours**: Score = 0.2

### 4. Dependency Score (0.0 - 1.0)
- Tasks that block other tasks receive higher scores
- **No dependents**: Score = 0.0
- **1-2 dependents**: Score = 0.3
- **3-5 dependents**: Score = 0.6
- **6+ dependents**: Score = 1.0

### Scoring Strategies

The algorithm supports four different weighting strategies:

1. **Smart Balance** (Default): Urgency(30%) + Importance(30%) + Effort(20%) + Dependencies(20%)
2. **Fastest Wins**: Effort(70%) + Importance(30%)
3. **High Impact**: Importance(80%) + Urgency(20%)
4. **Deadline Driven**: Urgency(80%) + Importance(20%)

## Design Decisions

### 1. **Multi-Strategy Approach**
- Implemented multiple sorting strategies to accommodate different work styles and priorities
- Users can switch between strategies based on their current needs

### 2. **Circular Dependency Detection**
- Implemented cycle detection using depth-first search to prevent infinite loops
- Returns error if circular dependencies are found

### 3. **Overdue Task Handling**
- Overdue tasks receive penalty scores > 1.0 to ensure they surface to the top
- Penalty increases with days overdue but is capped to prevent extreme scores

### 4. **Flexible Input Methods**
- Individual task form for single entries
- JSON bulk input for power users or data import
- Real-time validation and error handling

### 5. **Responsive Design**
- Mobile-first CSS approach
- Grid layout that adapts to different screen sizes
- Clean, professional interface focusing on usability

## Time Breakdown

- **Backend Development**: ~2.5 hours
  - Django setup and configuration: 30 min
  - Models and serializers: 30 min
  - Scoring algorithm development: 90 min
  - API views and error handling: 30 min

- **Frontend Development**: ~1.5 hours
  - HTML structure and forms: 30 min
  - CSS styling and responsiveness: 45 min
  - JavaScript functionality and API integration: 45 min

- **Testing and Documentation**: ~1 hour
  - Unit tests for scoring algorithm: 30 min
  - README and documentation: 30 min

**Total Time**: ~5 hours

## API Endpoints

### POST /api/tasks/analyze/
Analyzes and sorts a list of tasks by priority score.

**Request Body:**
```json
{
  "tasks": [
    {
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": []
    }
  ],
  "strategy": "smart_balance"
}
```

**Response:**
```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": [],
      "priority_score": 0.725,
      "explanation": "Due in 2 days; High importance"
    }
  ]
}
```

### POST /api/tasks/suggest/
Returns the top 3 recommended tasks for today.

**Request/Response**: Same format as analyze endpoint, but returns only top 3 tasks.

## Running Tests

```bash
cd backend
python manage.py test tasks
```

## Future Improvements

Given more time, I would implement:

1. **Enhanced Dependency Visualization**
   - Interactive dependency graph using D3.js or similar
   - Visual indication of circular dependencies

2. **Machine Learning Integration**
   - Learn from user feedback on task completion
   - Adjust algorithm weights based on user behavior patterns

3. **Advanced Date Intelligence**
   - Consider weekends, holidays, and working hours
   - Time zone support for distributed teams

4. **Collaboration Features**
   - Multi-user support with shared task lists
   - Team-based priority scoring

5. **Data Persistence**
   - Full CRUD operations for tasks
   - Task history and completion tracking
   - Export capabilities (CSV, JSON, etc.)

6. **Performance Optimizations**
   - Caching for frequently accessed calculations
   - Batch processing for large task lists
   - Database indexing for faster queries

## Technical Considerations

- **Scalability**: Current algorithm is O(n²) for dependency calculations, could be optimized for larger datasets
- **Security**: Added CORS headers for development; would need proper authentication for production
- **Error Handling**: Comprehensive validation and user-friendly error messages
- **Code Quality**: Modular design with separation of concerns between scoring logic and API handling