export default function Sidebar() {
  return (
    <div className="w-64 bg-zinc-950 border-r border-zinc-800 p-6">
      
      <h1 className="text-2xl font-bold">
        Creator OS
      </h1>

      <div className="mt-10 space-y-4 text-zinc-400">

        <p className="hover:text-white cursor-pointer">
          Dashboard
        </p>

        <p className="hover:text-white cursor-pointer">
          Gianna
        </p>

        <p className="hover:text-white cursor-pointer">
          Fiona
        </p>

        <p className="hover:text-white cursor-pointer">
          Cressida
        </p>

        <p className="hover:text-white cursor-pointer">
          Assets
        </p>

        <p className="hover:text-white cursor-pointer">
          Prompts
        </p>

        <p className="hover:text-white cursor-pointer">
          Tasks
        </p>

        <p className="hover:text-white cursor-pointer">
          Settings
        </p>

      </div>
    </div>
  )
}