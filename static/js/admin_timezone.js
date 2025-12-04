// static/js/admin_timezone.js
document.addEventListener('DOMContentLoaded', function() {
    // Convertir toutes les dates UTC en heure locale
    function convertUTCToLocal() {
        // Cherche tous les éléments avec data-utc-date
        document.querySelectorAll('[data-utc-date]').forEach(element => {
            const utcDateStr = element.getAttribute('data-utc-date');
            if (utcDateStr) {
                const utcDate = new Date(utcDateStr);
                const localDate = utcDate.toLocaleString('fr-FR', {
                    timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone,
                    day: '2-digit',
                    month: '2-digit',
                    year: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit'
                });
                element.textContent = localDate;
                element.title = 'Heure locale de votre ordinateur';
            }
        });
    }
    
    // Exécuter au chargement et toutes les 30 secondes (pour les mises à jour en temps réel)
    convertUTCToLocal();
    setInterval(convertUTCToLocal, 30000);
    
    // Afficher le fuseau horaire de l'admin
    const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    console.log(`🌍 Fuseau horaire admin: ${timezone}`);
    
    // Optionnel: Afficher un badge avec le fuseau
    const adminBar = document.getElementById('user-tools');
    if (adminBar) {
        const timezoneBadge = document.createElement('span');
        timezoneBadge.style.cssText = `
            background: #E30613;
            color: white;
            padding: 2px 8px;
            border-radius: 10px;
            font-size: 11px;
            margin-left: 10px;
        `;
        timezoneBadge.textContent = `🕐 ${timezone}`;
        adminBar.appendChild(timezoneBadge);
    }
});