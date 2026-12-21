document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('complaintForm');
  if (form) form.addEventListener('submit', (event) => {
    const description = form.querySelector('[name="description"]');
    if (description.value.trim().length < 10) {
      event.preventDefault(); alert('Please provide at least 10 characters describing the complaint.');
    }
  });
  document.querySelectorAll('input, textarea').forEach((field) => {
    field.addEventListener('input', () => field.classList.remove('invalid'));
  });
});
