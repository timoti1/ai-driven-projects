class JobMarketplace:
    """Job postings and resume/candidate matching."""

    def __init__(self):
        self.job_listings = []
        self.resumes = []

    def post_job(self, job_title, company, requirements):
        self.job_listings.append({
            "job_title": job_title, "company": company, "requirements": requirements,
        })

    def remove_job(self, job):
        try:
            self.job_listings.remove(job)
        except ValueError:
            pass

    def submit_resume(self, name, skills, experience):
        self.resumes.append({"name": name, "skills": skills, "experience": experience})

    def withdraw_resume(self, resume):
        try:
            self.resumes.remove(resume)
        except ValueError:
            pass

    def search_jobs(self, criteria):
        return [job for job in self.job_listings if criteria in job.get("requirements", [])]

    @staticmethod
    def matches_requirements(resume, job):
        return set(job.get("requirements", [])).issubset(resume.get("skills", []))

    def get_job_applicants(self, job):
        return [resume for resume in self.resumes if self.matches_requirements(resume, job)]
