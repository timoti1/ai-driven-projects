def matches_requirements(job_requirements, resume_skills):
    """Return True when the resume skills satisfy every job requirement."""
    requirements = list(job_requirements or [])
    skills = list(resume_skills or [])
    for requirement in requirements:
        if requirement not in skills:
            return False
    return True


class JobMarketplace:
    """
    This is a class that provides functionalities to publish positions, remove positions, submit resumes, withdraw resumes, search for positions, and obtain candidate information.
    """

    def __init__(self):
        self.job_listings = []
        self.resumes = []

    def post_job(self, job_title, company, requirements):
        """
        This function is used to publish positions,and add the position information to the job_listings list.
        :param job_title: The title of the position,str.
        :param company: The company of the position,str.
        :param requirements: The requirements of the position,list.
        :return: None
        >>> jobMarketplace = JobMarketplace()
        >>> jobMarketplace.post_job("Software Engineer", "ABC Company", ['requirement1', 'requirement2'])
        >>> jobMarketplace.job_listings
        [{'job_title': 'Software Engineer', 'company': 'ABC Company', 'requirements': ['requirement1', 'requirement2']}]

        """
        self.job_listings.append({
            'job_title': job_title,
            'company': company,
            'requirements': requirements,
        })
        return None

    def remove_job(self, job):
        """
        This function is used to remove positions,and remove the position information from the job_listings list.
        :param job: The position information to be removed,dict.
        :return: None
        >>> jobMarketplace = JobMarketplace()
        >>> jobMarketplace.job_listings = [{"job_title": "Software Engineer", "company": "ABC Company", "requirements": ['requirement1', 'requirement2']}]
        >>> jobMarketplace.remove_job(jobMarketplace.job_listings[0])
        >>> jobMarketplace.job_listings
        []

        """
        if job in self.job_listings:
            self.job_listings.remove(job)
        return None

    def submit_resume(self, name, skills, experience):
        """
        This function is used to submit resumes,and add the resume information to the resumes list.
        :param name: The name of the resume,str.
        :param skills: The skills of the resume,list.
        :param experience: The experience of the resume,str.
        :return: None
        >>> jobMarketplace = JobMarketplace()
        >>> jobMarketplace.submit_resume("Tom", ['skill1', 'skill2'], "experience")
        >>> jobMarketplace.resumes
        [{'name': 'Tom', 'skills': ['skill1', 'skill2'], 'experience': 'experience'}]

        """
        self.resumes.append({
            'name': name,
            'skills': skills,
            'experience': experience,
        })
        return None

    def withdraw_resume(self, resume):
        """
        This function is used to withdraw resumes,and remove the resume information from the resumes list.
        :param resume: The resume information to be removed,dict.
        :return: None
        >>> jobMarketplace = JobMarketplace()
        >>> jobMarketplace.resumes = [{"name": "Tom", "skills": ['skill1', 'skill2'], "experience": "experience"}]
        >>> jobMarketplace.withdraw_resume(jobMarketplace.resumes[0])
        >>> jobMarketplace.resumes
        []

        """
        if resume in self.resumes:
            self.resumes.remove(resume)
        return None

    def search_jobs(self, criteria):
        """
        This function is used to search for positions,and return the position information that meets the requirements.
        :param criteria: The requirements of the position,str.
        :return: The position information that meets the requirements,list.
        >>> jobMarketplace = JobMarketplace()
        >>> jobMarketplace.job_listings = [{"job_title": "Software Engineer", "company": "ABC Company", "requirements": ['skill1', 'skill2']}]
        >>> jobMarketplace.search_jobs("skill1")
        [{'job_title': 'Software Engineer', 'company': 'ABC Company', 'requirements': ['skill1', 'skill2']}]

        """
        matching_jobs = []
        for job in self.job_listings:
            if self._matches_criteria(job, criteria):
                matching_jobs.append(job)
        return matching_jobs

    @staticmethod
    def _matches_criteria(job, criteria):
        requirements = job.get('requirements', [])
        if criteria is None:
            return True
        if isinstance(criteria, str):
            if criteria in requirements:
                return True
            for field in ('job_title', 'company'):
                value = job.get(field)
                if isinstance(value, str) and criteria in value:
                    return True
            return False
        if isinstance(criteria, dict):
            for key, value in criteria.items():
                if key == 'requirements':
                    if not all(requirement in requirements for requirement in value):
                        return False
                elif job.get(key) != value:
                    return False
            return True
        if isinstance(criteria, (list, tuple, set)):
            return all(requirement in requirements for requirement in criteria)
        return criteria in requirements

    @staticmethod
    def matches_requirements(resume, job):
        """Whether the given resume satisfies the requirements of the given job."""
        if isinstance(resume, dict) and isinstance(job, dict):
            return matches_requirements(job.get('requirements', []), resume.get('skills', []))
        return matches_requirements(job, resume)

    def get_job_applicants(self, job):
        """
        This function is used to obtain candidate information,and return the candidate information that meets the requirements by calling the matches_requirements function.
        :param job: The position information,dict.
        :return: The candidate information that meets the requirements,list.
        >>> jobMarketplace = JobMarketplace()
        >>> jobMarketplace.resumes = [{"name": "Tom", "skills": ['skill1', 'skill2'], "experience": "experience"}]
        >>> jobMarketplace.job_listings = [{"job_title": "Software Engineer", "company": "ABC Company", "requirements": ['skill1', 'skill2']}]
        >>> jobMarketplace.get_job_applicants(jobMarketplace.job_listings[0])
        [{'name': 'Tom', 'skills': ['skill1', 'skill2'], 'experience': 'experience'}]

        """
        return [
            resume for resume in self.resumes
            if matches_requirements(job.get('requirements', []), resume.get('skills', []))
        ]

    def get_job_listings(self):
        """Return all currently published positions."""
        return self.job_listings

    def get_resumes(self):
        """Return all currently submitted resumes."""
        return self.resumes
