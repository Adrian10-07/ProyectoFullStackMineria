// 1. Al cargar la página, obtener la lista de equipos de la API
document.addEventListener('DOMContentLoaded', async () => {
    try {
        const response = await fetch('http://127.0.0.1:8000/api/equipos');
        const equipos = await response.json();
        
        const selector = document.getElementById('team-selector');
        equipos.forEach(equipo => {
            const option = document.createElement('option');
            option.value = equipo.TEAM_ID;
            option.textContent = equipo.TEAM_NAME;
            selector.appendChild(option);
        });
    } catch (error) {
        console.error("Error al cargar equipos:", error);
    }
});

// 2. Cuando el usuario selecciona un equipo, auto-llenar los campos
document.getElementById('team-selector').addEventListener('change', async (e) => {
    const teamId = e.target.value;
    if (!teamId) return; // Si elige la opción vacía, no hace nada

    try {
        // Buscar los promedios en la API
        const response = await fetch(`http://127.0.0.1:8000/api/promedios/${teamId}`);
        const promedios = await response.json();

        // Llenar los inputs del formulario redondeando los valores
        document.getElementById('fg_pct').value = promedios.fg_pct.toFixed(3);
        document.getElementById('fg3_pct').value = promedios.fg3_pct.toFixed(3);
        document.getElementById('ft_pct').value = promedios.ft_pct.toFixed(3);
        document.getElementById('reb').value = Math.round(promedios.reb);
        document.getElementById('ast').value = Math.round(promedios.ast);
        document.getElementById('stl').value = Math.round(promedios.stl);
        document.getElementById('blk').value = Math.round(promedios.blk);
        document.getElementById('tov').value = Math.round(promedios.tov);
        document.getElementById('pf').value = Math.round(promedios.pf);
        
        // Opcional: Hacer un pequeño destello visual para mostrar que se llenó
        alert("¡Estadísticas promedio del equipo cargadas desde el Data Warehouse!");
    } catch (error) {
        console.error("Error al cargar promedios:", error);
    }
});

// 3. El mismo código que ya tenías para predecir al enviar el formulario
document.getElementById('prediction-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button');
    const textoOriginal = btn.innerText;
    btn.innerText = 'Calculando...';

    const stats = {
        is_home: parseInt(document.getElementById('is_home').value),
        fg_pct: parseFloat(document.getElementById('fg_pct').value),
        fg3_pct: parseFloat(document.getElementById('fg3_pct').value),
        ft_pct: parseFloat(document.getElementById('ft_pct').value),
        reb: parseInt(document.getElementById('reb').value),
        ast: parseInt(document.getElementById('ast').value),
        stl: parseInt(document.getElementById('stl').value),
        blk: parseInt(document.getElementById('blk').value),
        tov: parseInt(document.getElementById('tov').value),
        pf: parseInt(document.getElementById('pf').value)
    };

    try {
        const response = await fetch('http://127.0.0.1:8000/api/predecir', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(stats)
        });

        if (!response.ok) throw new Error('Error en la API');
        const data = await response.json();

        const resPronostico = document.getElementById('res-pronostico');
        resPronostico.innerText = data.pronostico;
        resPronostico.className = data.pronostico === 'Victoria' ? 'value victoria' : 'value derrota';

        document.getElementById('res-probabilidad').innerText = data.probabilidad_victoria;
        document.getElementById('res-margen').innerText = data.margen_puntos_proyectado;

    } catch (error) {
        alert('Hubo un error al conectar con el modelo.');
    } finally {
        btn.innerText = textoOriginal;
    }
});