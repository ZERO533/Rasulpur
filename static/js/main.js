document.querySelectorAll(".faq-question").forEach((button) => {
    button.addEventListener("click", () => {
        button.closest(".faq-item").classList.toggle("open");
    });
});

const applicantRoleRow = document.querySelector("[data-applicant-role-field]");
const resumeRow = document.querySelector("[data-resume-field]");

if (applicantRoleRow && resumeRow) {
    const roleSelect = applicantRoleRow.querySelector("select");
    const resumeInput = resumeRow.querySelector("input");

    const syncAdmissionFields = () => {
        const isTeacher = roleSelect && roleSelect.value === "teacher";
        resumeRow.hidden = !isTeacher;
        if (resumeInput) {
            resumeInput.required = isTeacher;
        }
    };

    syncAdmissionFields();
    roleSelect?.addEventListener("change", syncAdmissionFields);
}
