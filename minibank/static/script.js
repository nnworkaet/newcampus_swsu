// MiniBank - Client-side JavaScript

// Вывод в консоль для демонстрации доступа к cookies
console.log('%c⚠️ Доступ к cookies:', 'color: red; font-weight: bold; font-size: 16px');
console.log('document.cookie =', document.cookie);
console.log('%cЭто уязвимость! В защищенном приложении cookies должны быть HttpOnly', 'color: orange');

// Подтверждение при выходе
document.addEventListener('DOMContentLoaded', function() {
    const logoutLink = document.querySelector('.logout');
    if (logoutLink) {
        logoutLink.addEventListener('click', function(e) {
            if (!confirm('Вы уверены, что хотите выйти?')) {
                e.preventDefault();
            }
        });
    }
});

// Автофокус на первое поле формы
const firstInput = document.querySelector('input[type="text"], input[type="password"]');
if (firstInput) {
    firstInput.focus();
}