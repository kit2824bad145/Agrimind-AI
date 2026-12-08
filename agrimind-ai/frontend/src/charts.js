import { Chart, CategoryScale, LinearScale, BarElement, LineElement, PointElement, ArcElement, Tooltip, Legend, Filler } from 'chart.js'
Chart.register(CategoryScale, LinearScale, BarElement, LineElement, PointElement, ArcElement, Tooltip, Legend, Filler)
Chart.defaults.font.family = 'Inter, system-ui, sans-serif'; Chart.defaults.color = '#3F5F4A'
export const G = ['#16A34A', '#4ADE80', '#86EFAC', '#15803D', '#F59E0B', '#EF4444']
export const opts = (extra = {}) => ({ responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { grid: { display: false } }, y: { grid: { color: '#E6F0E8' }, beginAtZero: true } }, ...extra })
