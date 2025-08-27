const Home: React.FC = () => {
    return (
    <div className="flex flex-col items-center justify-center min-h-[calc(100vh-4rem)] bg-gradient-to-b from-blue-50 to-white p-4">
        <div className="max-w-3xl text-center">
            <h1 className="text-4xl font-extrabold text-blue-800 mb-6">Welcome to ChatbotAI</h1>
            <p className="text-lg text-gray-700">
            </p>
        </div>
        <div className="grid grid-cols-1 gap-6 mt-10 w-full max-w-4xl md:grid-cols-3">
            <div className="p-6 bg-white rounded-lg shadow">
                <h2 className="mb-2 text-xl font-semibold"></h2>
                <p className="text-sm text-gray-600"></p>
            </div>
            <div className="p-6 bg-white rounded-lg shadow">
                <h2 className="mb-2 text-xl font-semibold"></h2>
                <p className="text-sm text-gray-600"></p>
            </div>
            <div className="p-6 bg-white rounded-lg shadow">
                <h2 className="mb-2 text-xl font-semibold"></h2>
                <p className="text-sm text-gray-600"></p>
            </div>
        </div>
    </div>
  );
};

export default Home;