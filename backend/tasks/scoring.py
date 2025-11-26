from datetime import date

class TaskScorer:
    def __init__(self, strategy='smart_balance'):
        self.strategy = strategy
        
    def calculate_priority_score(self, task, all_tasks=None):
        if all_tasks is None:
            all_tasks = []
            
        # Validate task data
        if not self._validate_task(task):
            return 0.0
            
        urgency = self._calculate_urgency_score(task['due_date'])
        importance = self._calculate_importance_score(task['importance'])
        effort = self._calculate_effort_score(task['estimated_hours'])
        deps = self._calculate_dependency_score(task, all_tasks)
        
        if self.strategy == 'fastest_wins':
            return effort * 0.7 + importance * 0.3
        elif self.strategy == 'high_impact':
            return importance * 0.8 + urgency * 0.2
        elif self.strategy == 'deadline_driven':
            return urgency * 0.8 + importance * 0.2
        else:  # smart_balance
            return urgency * 0.3 + importance * 0.3 + effort * 0.2 + deps * 0.2
    
    def _validate_task(self, task):
        required_fields = ['title', 'due_date', 'estimated_hours', 'importance']
        return all(field in task and task[field] is not None for field in required_fields)
    
    def _calculate_urgency_score(self, due_date):
        if isinstance(due_date, str):
            due_date = date.fromisoformat(due_date)
        days = (due_date - date.today()).days
        
        if days < 0:  # Past due
            return min(1.5, 1.0 + abs(days) * 0.1)
        elif days == 0:  # Due today
            return 1.0
        elif days <= 3:  # Due within 3 days
            return 0.8
        elif days <= 7:  # Due within 1 week
            return 0.6
        elif days <= 14:  # Due within 2 weeks
            return 0.4
        else:  # Beyond 2 weeks
            return max(0.1, 0.4 / (days - 14 + 1))
    
    def _calculate_importance_score(self, importance):
        return max(0.1, min(1.0, importance / 10.0))
    
    def _calculate_effort_score(self, estimated_hours):
        if estimated_hours <= 1:
            return 1.0
        elif estimated_hours <= 4:
            return 0.8
        elif estimated_hours <= 8:
            return 0.6
        elif estimated_hours <= 16:
            return 0.4
        else:
            return 0.2
    
    def _calculate_dependency_score(self, task, all_tasks):
        task_id = task.get('id')
        if not task_id:
            return 0.0
        
        dependent_count = sum(1 for t in all_tasks if task_id in t.get('dependencies', []))
        
        if dependent_count == 0:
            return 0.0
        elif dependent_count <= 2:
            return 0.3
        elif dependent_count <= 5:
            return 0.6
        else:
            return 1.0
    
    def generate_explanation(self, task):
        if isinstance(task['due_date'], str):
            due_date = date.fromisoformat(task['due_date'])
        else:
            due_date = task['due_date']
        
        days = (due_date - date.today()).days
        
        if days < 0:
            urgency_desc = f"Overdue by {abs(days)} day(s)"
        elif days == 0:
            urgency_desc = "Due today"
        elif days <= 3:
            urgency_desc = f"Due in {days} day(s)"
        else:
            urgency_desc = f"Due in {days} days"
        
        importance_desc = "High" if task['importance'] >= 8 else "Medium" if task['importance'] >= 5 else "Low"
        effort_desc = "Quick" if task['estimated_hours'] <= 2 else "Medium" if task['estimated_hours'] <= 8 else "Long"
        
        return f"{urgency_desc}; {importance_desc} importance; {effort_desc} task"
    
    def detect_circular_dependencies(self, tasks):
        def has_cycle(task_id, visited, rec_stack, task_map):
            visited.add(task_id)
            rec_stack.add(task_id)
            
            if task_id in task_map:
                for dep in task_map[task_id].get('dependencies', []):
                    if dep not in visited:
                        if has_cycle(dep, visited, rec_stack, task_map):
                            return True
                    elif dep in rec_stack:
                        return True
            
            rec_stack.remove(task_id)
            return False
        
        task_map = {task.get('id'): task for task in tasks if task.get('id')}
        visited = set()
        
        for task in tasks:
            task_id = task.get('id')
            if task_id and task_id not in visited:
                if has_cycle(task_id, visited, set(), task_map):
                    return True
        return False