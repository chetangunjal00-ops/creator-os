export default function DashboardCard({ title, value }) {
  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-6">
      
      <p className="text-zinc-500">
        {title}
      </p>

      <h3 className="text-4xl font-bold mt-4">
        {value}
      </h3>

    </div>
  )
}