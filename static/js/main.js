document.addEventListener('DOMContentLoaded', function() {
    
    // =======================================================
    // 1. DESVANECIMIENTO AUTOMÁTICO DE MENSAJES (Flash)
    // =======================================================
    const flashMessages = document.querySelectorAll('.flash-message');
    if (flashMessages.length > 0) {
        setTimeout(() => {
            flashMessages.forEach(msg => {
                msg.style.transition = "opacity 0.5s ease";
                msg.style.opacity = "0";
                setTimeout(() => msg.remove(), 500); // Lo borra del HTML
            });
        }, 4000); // Espera 4 segundos antes de desaparecer
    }

    // =======================================================
    // 2. BUSCADOR EN TIEMPO REAL PARA LAS TABLAS
    // =======================================================
    const searchInput = document.getElementById('tableSearch');
    if (searchInput) {
        searchInput.addEventListener('keyup', function() {
            const value = this.value.toLowerCase();
            const rows = document.querySelectorAll('.data-table tbody tr');

            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                // Si el texto coincide, muestra la fila. Si no, la oculta.
                row.style.display = text.includes(value) ? '' : 'none';
            });
        });
    }

    // =======================================================
    // 3. ALERTA DE CONFIRMACIÓN PARA ELIMINAR (SweetAlert2)
    // =======================================================
    const deleteForms = document.querySelectorAll('.form-eliminar');
    
    deleteForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault(); // ¡ALTO! Detiene el envío automático del formulario
            
            // Muestra la ventana bonita
            Swal.fire({
                title: '¿Estás seguro?',
                text: "No podrás revertir esta acción. Se borrará permanentemente.",
                icon: 'warning',
                showCancelButton: true,
                confirmButtonColor: '#d33', // Rojo para confirmar
                cancelButtonColor: '#3085d6', // Azul para cancelar
                confirmButtonText: 'Sí, eliminar',
                cancelButtonText: 'Cancelar',
                background: '#fff',
                reverseButtons: true, // Pone el botón de cancelar primero (más seguro)
                customClass: {
                    popup: 'animated fadeInDown'
                }
            }).then((result) => {
                if (result.isConfirmed) {
                    // Solo si el usuario da clic en "Sí", enviamos el formulario manualmente
                    this.submit(); 
                }
            });
        });
    });

});