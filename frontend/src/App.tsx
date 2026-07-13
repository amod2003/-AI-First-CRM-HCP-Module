import Header from "./components/layout/Header";
import LogInteractionScreen from "./components/layout/LogInteractionScreen";

export default function App() {
  return (
    <div className="flex min-h-screen flex-col">
      <Header />
      <LogInteractionScreen />
    </div>
  );
}
