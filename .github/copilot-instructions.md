<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# Smart Healthcare Assistant - Copilot Instructions

## Project Overview
This is a comprehensive healthcare platform built with the FARM stack (FastAPI, React, MongoDB) that provides AI-powered disease prediction, health monitoring, and intelligent chatbot assistance.

## Technology Stack
- **Backend**: FastAPI (Python), MongoDB with Beanie ODM, Scikit-learn, Transformers
- **Frontend**: React 18 with TypeScript, Material-UI, React Query, Recharts
- **AI/ML**: Scikit-learn for disease prediction, Hugging Face Transformers for chatbot
- **Database**: MongoDB for flexible health data storage

## Code Style Guidelines

### Backend (Python/FastAPI)
- Follow PEP 8 style guidelines
- Use type hints for all function parameters and return values
- Use Pydantic models for request/response validation
- Implement proper error handling with HTTPException
- Use async/await for database operations
- Structure code with clear separation of concerns (routes, models, services)

### Frontend (React/TypeScript)
- Use functional components with hooks
- Implement proper TypeScript typing for all props and state
- Use Material-UI components and follow their design patterns
- Implement proper error boundaries and loading states
- Use React Query for data fetching and caching
- Follow component composition patterns

### Database (MongoDB/Beanie)
- Use Beanie Document models for MongoDB collections
- Implement proper indexing for query optimization
- Use ObjectId for document references
- Implement data validation at the model level

## Security Considerations
- Always validate user input
- Use JWT tokens for authentication
- Implement proper CORS configuration
- Never expose sensitive data in API responses
- Use environment variables for secrets

## Healthcare Domain Specific Guidelines
- Always include disclaimers about medical advice
- Implement proper data privacy measures (HIPAA considerations)
- Use appropriate medical terminology
- Provide clear risk level indicators
- Include emergency detection mechanisms in chat features

## Component Patterns

### API Routes
```python
@router.post("/endpoint", response_model=ResponseModel)
async def endpoint_function(
    request_data: RequestModel,
    current_user: User = Depends(get_current_user)
):
    # Implementation
```

### React Components
```typescript
interface ComponentProps {
  // Define props with proper types
}

const Component: React.FC<ComponentProps> = ({ prop1, prop2 }) => {
  // Use hooks for state management
  // Implement proper error handling
  // Return JSX with proper accessibility
};
```

### Database Models
```python
class HealthModel(Document):
    user_id: ObjectId = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    # Other fields with proper validation
    
    class Settings:
        collection = "collection_name"
```

## Testing Guidelines
- Write unit tests for all business logic
- Use pytest for backend testing
- Use Jest and React Testing Library for frontend testing
- Mock external dependencies and API calls
- Test error scenarios and edge cases

## Performance Considerations
- Implement pagination for large datasets
- Use proper database indexing
- Implement caching where appropriate
- Optimize API response sizes
- Use lazy loading for components

## Accessibility
- Use semantic HTML elements
- Implement proper ARIA labels
- Ensure keyboard navigation support
- Maintain proper color contrast ratios
- Test with screen readers

## Documentation
- Document all API endpoints with proper examples
- Include JSDoc comments for complex functions
- Maintain up-to-date README files
- Document environment variable requirements
- Include setup and deployment instructions

Remember: This is a healthcare application where accuracy, privacy, and user safety are paramount. Always consider the medical context when implementing features and ensure proper validation and error handling.
