import axios from 'axios';

const apiClient = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  headers: { 'Content-Type': 'application/json' },
});

// ── Data Collection & Admin ───────────────────────────────────────────────
export const triggerCollection = () => apiClient.post('/collector/run').then((r) => r.data);

// ── Dashboard / Stats ─────────────────────────────────────────────────────
export const fetchJobs = () => apiClient.get('/jobs').then((r) => r.data);
export const fetchDashboardStats = () => apiClient.get('/stats/dashboard').then((r) => r.data);
export const fetchTopSkills = () => apiClient.get('/stats/top-skills').then((r) => r.data);

// ── Salary ────────────────────────────────────────────────────────────────
export const fetchSalaryBySkill = (skill: string) => apiClient.get(`/salary/skill/${skill}`).then((r) => r.data);
export const fetchSalaryByCountry = (country: string) => apiClient.get(`/salary/country/${country}`).then((r) => r.data);
export const fetchSalaryDistribution = () => apiClient.get('/salary/distribution').then((r) => r.data);

// ── Skills ────────────────────────────────────────────────────────────────
export const fetchSkills = () => apiClient.get('/skills').then((r) => r.data);
export const fetchSkillsByCategory = (category: string) => apiClient.get(`/skills/category/${category}`).then((r) => r.data);

// ── Geographic ────────────────────────────────────────────────────────────
export const fetchCountryStats = () => apiClient.get('/geo/countries').then((r) => r.data);
export const fetchRemoteVsOnsite = () => apiClient.get('/geo/remote-vs-onsite').then((r) => r.data);

// ── Trends ────────────────────────────────────────────────────────────────
export const fetchAvailableTrendSkills = (limit = 50) => 
  apiClient.get('/trends/available', { params: { limit } }).then((r) => r.data);
export const compareSkills = (skills: string[]) => 
  apiClient.get('/trends/compare', { params: { skills: skills.join(',') } }).then((r) => r.data);

// ── Forecast ──────────────────────────────────────────────────────────────
export const fetchForecastableSkills = (minPoints = 3) =>
  apiClient.get('/forecast/skills', { params: { min_points: minPoints } }).then((r) => r.data);
export const fetchSkillForecast = (skillName: string, periods = 6) =>
  apiClient.get(`/forecast/skill/${skillName}`, { params: { periods } }).then((r) => r.data);

// ── Reports & Advisor ─────────────────────────────────────────────────────
export const fetchReports = () => apiClient.get('/reports').then((r) => r.data);
export const fetchCareerAdvice = (skill: string) => apiClient.get(`/advisor/advice/${skill}`).then((r) => r.data);
export const fetchCompanies = () => apiClient.get('/companies').then((r) => r.data);