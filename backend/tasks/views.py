from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .scoring import TaskScorer

@api_view(['POST'])
def analyze_tasks(request):
    tasks = request.data.get('tasks', [])
    strategy = request.data.get('strategy', 'smart_balance')
    
    if not tasks:
        return Response({'error': 'No tasks provided'}, status=status.HTTP_400_BAD_REQUEST)
    
    scorer = TaskScorer(strategy)
    
    # Check for circular dependencies
    if scorer.detect_circular_dependencies(tasks):
        return Response({'error': 'Circular dependencies detected'}, status=status.HTTP_400_BAD_REQUEST)
    
    scored_tasks = []
    
    for task in tasks:
        score = scorer.calculate_priority_score(task, tasks)
        if score > 0:  # Only include valid tasks
            scored_tasks.append({
                **task,
                'priority_score': round(score, 3),
                'explanation': scorer.generate_explanation(task)
            })
    
    scored_tasks.sort(key=lambda x: x['priority_score'], reverse=True)
    return Response({'tasks': scored_tasks})

@api_view(['GET', 'POST'])
def suggest_tasks(request):
    tasks = request.data.get('tasks', [])
    strategy = request.data.get('strategy', 'smart_balance')
    
    if not tasks:
        return Response({'error': 'No tasks provided'}, status=status.HTTP_400_BAD_REQUEST)
    
    scorer = TaskScorer(strategy)
    
    # Check for circular dependencies
    if scorer.detect_circular_dependencies(tasks):
        return Response({'error': 'Circular dependencies detected'}, status=status.HTTP_400_BAD_REQUEST)
    
    scored_tasks = []
    
    for task in tasks:
        score = scorer.calculate_priority_score(task, tasks)
        if score > 0:  # Only include valid tasks
            scored_tasks.append({
                **task,
                'priority_score': round(score, 3),
                'explanation': scorer.generate_explanation(task)
            })
    
    scored_tasks.sort(key=lambda x: x['priority_score'], reverse=True)
    return Response({'suggestions': scored_tasks[:3]})