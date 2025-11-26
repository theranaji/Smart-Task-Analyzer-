from django.test import TestCase
from datetime import date, timedelta
from .scoring import TaskScorer

class TaskScorerTestCase(TestCase):
    def setUp(self):
        self.scorer = TaskScorer()
        self.sample_task = {
            'id': 1,
            'title': 'Test Task',
            'due_date': date.today().isoformat(),
            'estimated_hours': 4,
            'importance': 7,
            'dependencies': []
        }
    
    def test_overdue_tasks_get_penalty_score(self):
        overdue_score = self.scorer._calculate_urgency_score(date.today() - timedelta(days=2))
        today_score = self.scorer._calculate_urgency_score(date.today())
        self.assertGreater(overdue_score, today_score)
        self.assertGreater(overdue_score, 1.0)
    
    def test_urgency_score_ranges(self):
        # Past due should be > 1.0
        past_due = self.scorer._calculate_urgency_score(date.today() - timedelta(days=1))
        self.assertGreater(past_due, 1.0)
        
        # Due today should be 1.0
        today = self.scorer._calculate_urgency_score(date.today())
        self.assertEqual(today, 1.0)
        
        # Due in 3 days should be 0.8
        three_days = self.scorer._calculate_urgency_score(date.today() + timedelta(days=3))
        self.assertEqual(three_days, 0.8)
    
    def test_effort_score_calculation(self):
        self.assertEqual(self.scorer._calculate_effort_score(0.5), 1.0)  # <= 1 hour
        self.assertEqual(self.scorer._calculate_effort_score(3), 0.8)    # <= 4 hours
        self.assertEqual(self.scorer._calculate_effort_score(6), 0.6)    # <= 8 hours
        self.assertEqual(self.scorer._calculate_effort_score(12), 0.4)   # <= 16 hours
        self.assertEqual(self.scorer._calculate_effort_score(20), 0.2)   # > 16 hours
    
    def test_dependency_score_calculation(self):
        tasks = [
            {'id': 1, 'dependencies': []},
            {'id': 2, 'dependencies': [1]},
            {'id': 3, 'dependencies': [1]}
        ]
        
        # Task 1 has 2 dependents
        score = self.scorer._calculate_dependency_score(tasks[0], tasks)
        self.assertEqual(score, 0.3)
        
        # Task 2 has no dependents
        score = self.scorer._calculate_dependency_score(tasks[1], tasks)
        self.assertEqual(score, 0.0)
    
    def test_different_strategies(self):
        task = self.sample_task.copy()
        
        smart_scorer = TaskScorer('smart_balance')
        fast_scorer = TaskScorer('fastest_wins')
        impact_scorer = TaskScorer('high_impact')
        deadline_scorer = TaskScorer('deadline_driven')
        
        smart_score = smart_scorer.calculate_priority_score(task)
        fast_score = fast_scorer.calculate_priority_score(task)
        impact_score = impact_scorer.calculate_priority_score(task)
        deadline_score = deadline_scorer.calculate_priority_score(task)
        
        # All scores should be different
        scores = [smart_score, fast_score, impact_score, deadline_score]
        self.assertEqual(len(set(scores)), 4)
    
    def test_invalid_task_handling(self):
        invalid_task = {'title': 'Incomplete'}
        score = self.scorer.calculate_priority_score(invalid_task)
        self.assertEqual(score, 0.0)
    
    def test_circular_dependency_detection(self):
        # No circular dependencies
        tasks_no_cycle = [
            {'id': 1, 'dependencies': []},
            {'id': 2, 'dependencies': [1]}
        ]
        self.assertFalse(self.scorer.detect_circular_dependencies(tasks_no_cycle))
        
        # Circular dependencies
        tasks_with_cycle = [
            {'id': 1, 'dependencies': [2]},
            {'id': 2, 'dependencies': [1]}
        ]
        self.assertTrue(self.scorer.detect_circular_dependencies(tasks_with_cycle))
    
    def test_explanation_generation(self):
        task = self.sample_task.copy()
        explanation = self.scorer.generate_explanation(task)
        self.assertIn('Due today', explanation)
        self.assertIn('importance', explanation)
    
    def test_importance_score_bounds(self):
        self.assertEqual(self.scorer._calculate_importance_score(1), 0.1)
        self.assertEqual(self.scorer._calculate_importance_score(10), 1.0)
        self.assertEqual(self.scorer._calculate_importance_score(5), 0.5)