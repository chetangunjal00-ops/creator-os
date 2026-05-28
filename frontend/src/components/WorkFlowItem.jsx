export default function WorkflowItem({ task }) {
  return (
    <div className="bg-zinc-950 rounded-2xl p-4 border border-zinc-800 hover:border-zinc-600 transition">
      {task}
    </div>
  )
}