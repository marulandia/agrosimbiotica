document.addEventListener('DOMContentLoaded', function() {
    const btn = document.getElementById('toggle-theme');
    const body = document.body;
    if (!btn) return;
    const icon = btn.querySelector('i');
    // Función para actualizar el icono
    function updateIcon() {
        if (body.classList.contains('light-mode')) {
            icon.classList.remove('bi-moon');
            icon.classList.add('bi-sun');
            btn.title = 'Modo claro';
        } else {
            icon.classList.remove('bi-sun');
            icon.classList.add('bi-moon');
            btn.title = 'Modo oscuro';
        }
    }
    // Cargar preferencia
    if (localStorage.getItem('theme') === 'light') {
        body.classList.add('light-mode');
    }
    updateIcon();
    btn.addEventListener('click', function() {
        body.classList.toggle('light-mode');
        // Guardar preferencia
        if (body.classList.contains('light-mode')) {
            localStorage.setItem('theme', 'light');
        } else {
            localStorage.setItem('theme', 'dark');
        }
        updateIcon();
    });
});
