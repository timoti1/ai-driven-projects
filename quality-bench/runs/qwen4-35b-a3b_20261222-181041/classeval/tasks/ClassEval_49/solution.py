class JobMarketplace:
    """
    This is a class that provides functionalities to publish positions, remove positions, submit resumes, withdraw resumes, search for positions, and obtain candidate information.
    """

    def __init__(self):
        self.job_listings = []
        self.resumes = []

    def post_job(self, job_title, company, requirements):
        """
        Publish a position and add its information to job_listings.
        """
        self.job_listings.append({
            'job_title': job_title,
            'company': company,
            'requirements': requirements,
        })

    def remove_job(self, job):
        """
        Remove a position from job_listings.
        """
        if job in self.job_listings:
            self.job_listings.remove(job)

    def submit_resume(self, name, skills, experience):
        """
        Submit a resume and add its information to resumes.
        """
        self.resumes.append({
            'name': name,
            'skills': skills,
            'experience': experience,
        })

    def withdraw_resume(self, resume):
        """
        Withdraw a resume from resumes.
        """
        if resume in self.resumes:
            self.resumes.remove(resume)

    def search_jobs(self, criteria):
        """
        Search for positions matching the given criteria.
        """
        matches = []
        for job in self.job_listings:
            if criteria in job['requirements']:
                matches.append(job)
            elif criteria in job['job_title'] or criteria in job['company']:
                matches.append(job)
        return matches

    def matches_requirements(self, resume, job):
        """
        Check whether a resume satisfies all requirements of a job.
        """
        return all(skill in resume['skills'] for skill in job['requirements'])

    def get_job_applicants(self, job):
        """
        Return the candidates whose skills meet the job requirements.
        """
        return [
            resume for resume in self.resumes
            if self.matches_requirements(resume, job)
        ]