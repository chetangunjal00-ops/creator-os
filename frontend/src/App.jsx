import { useState, useEffect } from 'react'
import Sidebar from "./components/Sidebar"
import DashboardCard from "./components/DashboardCard"
import WorkflowItem from "./components/WorkflowItem"
import axios from 'axios'

export default function App() {
  const [summary, setSummary] = useState(null)
  const [dailyTasks, setDailyTasks] = useState(null)
  const [newTaskTitle, setNewTaskTitle] = useState("")
  const [newTaskInfluencer, setNewTaskInfluencer] = useState("")
  const [newTaskPriority, setNewTaskPriority] = useState("normal")
  const [isCreatingTask, setIsCreatingTask] = useState(false)
  const [createError, setCreateError] = useState("")

  useEffect(() => {
    axios.get('http://127.0.0.1:8010/api/summary')
      .then(response => setSummary(response.data))
      .catch(() => setSummary(null))
  }, [])

  useEffect(() => {
    axios.get('http://127.0.0.1:8010/api/daily-tasks')
      .then(response => setDailyTasks(response.data?.items ?? []))
      .catch(() => setDailyTasks([]))
  }, [])

  const refreshDailyTasks = () => {
    axios.get('http://127.0.0.1:8010/api/daily-tasks')
      .then(response => setDailyTasks(response.data?.items ?? []))
      .catch(() => setDailyTasks([]))
  }

  const handleCreateTask = async (event) => {
    event.preventDefault()
    if (!newTaskTitle.trim()) {
      setCreateError("Task title is required.")
      return
    }

    setIsCreatingTask(true)
    setCreateError("")

    try {
      await axios.post('http://127.0.0.1:8010/api/daily-tasks', {
  title: newTaskTitle,
  day: null,
  influencer: newTaskInfluencer || null,
  category: "daily",
  priority: newTaskPriority,
  notes: "",
})
      setNewTaskTitle("")
      setNewTaskInfluencer("")
      setNewTaskPriority("normal")
      refreshDailyTasks()
    } catch (error) {
      setCreateError("Unable to create task. Please try again.")
    } finally {
      setIsCreatingTask(false)
    }
  }

  return (
    <div className="min-h-screen bg-black text-white flex">

      {/* Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <div className="flex-1 p-8">

        {/* Header */}
        <div className="flex items-center justify-between">

          <div>
            <h2 className="text-4xl font-bold">
              Dashboard
            </h2>

            <p className="text-zinc-500 mt-2">
              AI Influencer Operating System
            </p>
          </div>

          <div className="bg-zinc-900 border border-zinc-800 px-4 py-2 rounded-xl">
            System Online
          </div>

        </div>

        {/* Cards */}
        <div className="grid grid-cols-3 gap-6 mt-10">

          <DashboardCard
            title="Today's Tasks"
            value={summary?.tasks?.due_today ?? 0}
          />

          <DashboardCard
            title="Assets Generated"
            value={summary?.global_folders ? Object.values(summary.global_folders).reduce((a, b) => a + b, 0) : 0}
          />

          <DashboardCard
            title="Pending Exports"
            value={summary?.global_folders?.exports ?? 0}
          />

        </div>

        {/* Workflow Section */}
        <div className="mt-10 bg-zinc-900 border border-zinc-800 rounded-3xl p-6">

          <h3 className="text-2xl font-semibold">
            Current Workflow
          </h3>

          <form
            className="mt-6 grid gap-4 rounded-3xl border border-zinc-800 bg-zinc-950 p-5"
            onSubmit={handleCreateTask}
          >
            <div className="grid gap-4 lg:grid-cols-3">
              <input
                className="w-full rounded-2xl border border-zinc-800 bg-black px-4 py-3 text-white outline-none transition focus:border-zinc-500"
                type="text"
                placeholder="Task title"
                value={newTaskTitle}
                onChange={(event) => setNewTaskTitle(event.target.value)}
              />

              <select
                className="w-full rounded-2xl border border-zinc-800 bg-black px-4 py-3 text-white outline-none transition focus:border-zinc-500"
                value={newTaskInfluencer}
                onChange={(event) => setNewTaskInfluencer(event.target.value)}
              >
                <option value="">No influencer</option>
                <option value="Gianna">Gianna</option>
                <option value="Fiona">Fiona</option>
                <option value="Cressida">Cressida</option>
              </select>

              <select
                className="w-full rounded-2xl border border-zinc-800 bg-black px-4 py-3 text-white outline-none transition focus:border-zinc-500"
                value={newTaskPriority}
                onChange={(event) => setNewTaskPriority(event.target.value)}
              >
                <option value="low">Low priority</option>
                <option value="normal">Normal priority</option>
                <option value="high">High priority</option>
              </select>
            </div>

            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              {createError ? (
                <p className="text-sm text-rose-400">{createError}</p>
              ) : (
                <p className="text-sm text-zinc-500">Add a daily task to the live workflow feed.</p>
              )}

              <button
                className="inline-flex items-center justify-center rounded-2xl bg-white px-5 py-3 text-sm font-semibold text-black transition hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
                type="submit"
                disabled={isCreatingTask}
              >
                {isCreatingTask ? 'Adding...' : 'Add Task'}
              </button>
            </div>
          </form>

          <div className="mt-6 space-y-4">
            {dailyTasks === null ? (
              <div className="text-zinc-500">Loading tasks...</div>
            ) : dailyTasks.length === 0 ? (
              <div className="text-zinc-500">No daily tasks found.</div>
            ) : (
              dailyTasks.map((task) => (
                <WorkflowItem key={task.id} task={task.title} />
              ))
            )}
          </div>

        </div>

      </div>

    </div>
  )
}