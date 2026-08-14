// import ResearchInput from "./components/ResearchInput";

// function App() {
//   const handleResearch = (question: string) => {
//     console.log("Research question:", question);
//   };

//   return (
//     <main className="min-h-screen bg-gray-50 flex items-center justify-center py-12">
//       <ResearchInput onSubmit={handleResearch} />
//     </main>
//   );
// }

// export default App;


import ResearchPage from "./pages/ResearchPage";
import "./App.css";

function App() {
  return (
    <ResearchPage />
  );
}

export default App;