let tasks = [];

document.getElementById('task-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const form = e.target;
    const task = {
        id: Date.now(),
        title: form.title.value,
        due_date: form.due_date.value,
        estimated_hours: parseFloat(form.estimated_hours.value),
        importance: parseInt(form.importance.value),
        dependencies: []
    };
    tasks.push(task);
    updateTaskList();
    form.reset();
});

document.getElementById('load-json').addEventListener('click', () => {
    const jsonInput = document.getElementById('json-input');
    try {
        const newTasks = JSON.parse(jsonInput.value);
        tasks = tasks.concat(newTasks.map((t, i) => ({id: Date.now() + i, ...t})));
        updateTaskList();
        jsonInput.value = '';
    } catch (e) {
        alert('Invalid JSON');
    }
});

document.getElementById('analyze-btn').addEventListener('click', async () => {
    const strategy = document.getElementById('strategy').value;
    const response = await fetch('http://127.0.0.1:8000/api/tasks/analyze/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({tasks, strategy})
    });
    const data = await response.json();
    displayResults(data.tasks);
});

function updateTaskList() {
    const taskList = document.getElementById('task-list');
    taskList.innerHTML = tasks.map((task, i) => `
        <div class="task-item">
            ${task.title} - Due: ${task.due_date}
            <button onclick="removeTask(${i})">Remove</button>
        </div>
    `).join('');
    document.getElementById('analyze-btn').disabled = tasks.length === 0;
}

function removeTask(index) {
    tasks.splice(index, 1);
    updateTaskList();
}

function displayResults(scoredTasks) {
    const results = document.getElementById('results');
    results.innerHTML = scoredTasks.map((task, i) => {
        const priorityClass = task.priority_score >= 0.7 ? 'priority-high' : 
                            task.priority_score >= 0.4 ? 'priority-medium' : 'priority-low';
        return `
            <div class="task-item ${priorityClass}">
                #${i + 1} ${task.title} - Score: ${task.priority_score}
            </div>
        `;
    }).join('');
}