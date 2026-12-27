const feedback = document.querySelector('#feedback');
const plan = document.querySelector('#plan');
const scenarios = {
  phone: { message: 'Plan ready: I will retrieve the phone and return to you.', steps: [['Understand request','complete'],['Navigate to bedroom','complete'],['Pick up phone','complete'],['Return to user','complete']] },
  help: { message: 'Safety path ready: I will ask a trusted person for help.', steps: [['Understand request','complete'],['Stop movement','complete'],['Prepare help escalation','complete'],['Wait for human confirmation','ready']] }
};
document.querySelectorAll('[data-command]').forEach((button) => button.addEventListener('click', () => {
  const scenario = scenarios[button.dataset.command];
  plan.innerHTML = scenario.steps.map((step, index) => '<div><span>0'+(index+1)+'</span><b>'+step[0]+'</b><em>'+step[1]+'</em></div>').join('');
  feedback.textContent = scenario.message;
  feedback.style.color = 'var(--cyan)';
}));
document.querySelector('#join-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const message = document.querySelector('#form-message');
  message.textContent = 'You are on the early list. Thank you for believing in SYNC.';
  message.style.color = 'var(--cyan)';
  event.target.reset();
});