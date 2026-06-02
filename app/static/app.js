const form = document.getElementById('login-form');
const result = document.getElementById('result');

form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;

    const response = await fetch('/api/login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ username, password })
    });

    const data = await response.json();
    result.textContent = data.message;
    result.style.color = data.success ? 'green' : 'red';
});
