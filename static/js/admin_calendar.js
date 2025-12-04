// static/js/admin_calendar.js
document.addEventListener('DOMContentLoaded', function() {
    const datetimeField = document.getElementById('id_appointment_datetime');

    if (datetimeField) {
        // Parse busy slots from backend
        const busySlots = window.busy_slots ? JSON.parse(window.busy_slots) : [];

        // Convert busy slots to Flatpickr format
        const disabledRanges = busySlots.map(slot => ({
            from: new Date(slot.from),
            to: new Date(slot.to)
        }));

        // Initialize Flatpickr
        flatpickr(datetimeField, {
            locale: "fr",
            enableTime: true,
            dateFormat: "d/m/Y H:i",
            time_24hr: true,
            minDate: "today",
            minuteIncrement: 15,
            disable: disabledRanges,
            
            // 🔥 AUTO-CONFIRM when date is selected
            onChange: function(selectedDates, dateStr, instance) {
                const statusField = document.getElementById('id_appointment_status');
                if (statusField && dateStr) {
                    statusField.value = 'confirmed';
                    
                    // Also update confirmed timestamp (optional)
                    const confirmedDateField = document.getElementById('id_appointment_confirmed_at_0');
                    const confirmedTimeField = document.getElementById('id_appointment_confirmed_at_1');
                    
                    if (confirmedDateField && confirmedTimeField) {
                        const now = new Date();
                        confirmedDateField.value = now.toISOString().split('T')[0];
                        confirmedTimeField.value = now.toTimeString().split(' ')[0].substring(0, 8);
                    }
                    
                    console.log('✅ RDV auto-confirmed!');
                }
            }
        });

        // 🔥 Set default duration to 45 minutes
        const durationField = document.getElementById('id_appointment_duration');
        if (durationField && !durationField.value) {
            durationField.value = 45;
        }

        // Optional: Add mini calendar (you can remove this if not needed)
        addMiniCalendar(disabledRanges);
    }

    function addMiniCalendar(disabledRanges) {
        const fieldContainer = datetimeField.closest('.fieldBox');
        if (!fieldContainer) return;

        const miniCalendar = document.createElement('div');
        miniCalendar.className = 'mini-calendar';
        miniCalendar.innerHTML = `
            <div style="margin-top: 15px; padding: 15px; background: #f9f9f9; border-radius: 8px; border: 1px solid #ddd;">
                <h4 style="margin-top: 0; color: #e30613;">📅 Créneaux occupés</h4>
                <div id="calendar-slots" style="margin-top: 10px; max-height: 200px; overflow-y: auto;"></div>
                <p style="font-size: 12px; color: #666; margin-top: 10px;">
                    <span style="background: #f44336; color: white; padding: 2px 5px; border-radius: 3px;">🔴</span> Créneau occupé
                </p>
            </div>
        `;
        fieldContainer.appendChild(miniCalendar);
        loadOccupiedSlots(disabledRanges);
    }

    function loadOccupiedSlots(disabledRanges) {
        const slotsContainer = document.getElementById('calendar-slots');
        if (!slotsContainer) return;

        if (disabledRanges.length === 0) {
            slotsContainer.innerHTML = '<p style="color: #4CAF50;">✅ Tous les créneaux sont disponibles</p>';
            return;
        }

        slotsContainer.innerHTML = disabledRanges.map(slot => `
            <div style="padding: 8px; margin-bottom: 5px; background: #FFEBEE; border-left: 3px solid #f44336; border-radius: 3px;">
                <div style="font-size: 12px; color: #C62828;">
                    🔴 ${new Date(slot.from).toLocaleDateString('fr-FR', {weekday: 'short', day: '2-digit', month: 'short'})} 
                    ${new Date(slot.from).getHours().toString().padStart(2,'0')}:${new Date(slot.from).getMinutes().toString().padStart(2,'0')}
                    → 
                    ${new Date(slot.to).getHours().toString().padStart(2,'0')}:${new Date(slot.to).getMinutes().toString().padStart(2,'0')}
                </div>
            </div>
        `).join('');
    }
    
    // 🔥 Auto-refresh page every 5 minutes to check for auto-completed appointments
    setInterval(() => {
        console.log('🔄 Checking for auto-completed appointments...');
        // You can add AJAX call here if needed
    }, 300000); // 5 minutes
});