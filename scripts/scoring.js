function category(score) {
  return score >= 70 ? 'Chaud' : score >= 40 ? 'Tiède' : 'Froid';
}
function scoreLead(lead) {
  const breakdown = {
    budget: lead.budget_mad >= 10000 ? 40 : 0,
    urgency: lead.urgent === true ? 30 : 0,
    service: ['IA', 'Développement web'].includes(lead.service) ? 20 : 0,
    company: lead.company.trim() ? 10 : 0,
  };
  const score = Object.values(breakdown).reduce((a, b) => a + b, 0);
  return { score, category: category(score), breakdown };
}
if (typeof module !== 'undefined') module.exports = { category, scoreLead };
