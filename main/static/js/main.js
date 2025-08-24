function showSection(sectionId) {
  const sections = ["chat-section", "dashboard-section", "resources-section", "professionals-section", "inbox-section"];
  sections.forEach(id => {
    const el = document.getElementById(id);
    if (el) el.classList.add("hidden");
  });
  const target = document.getElementById(sectionId);
  if (target) target.classList.remove("hidden");
}
