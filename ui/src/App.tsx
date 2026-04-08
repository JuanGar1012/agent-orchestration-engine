import { Navigate, RouterProvider, createBrowserRouter } from "react-router-dom";

import { Layout } from "./components/Layout";
import { ExecutionPage } from "./pages/ExecutionPage";
import { NewRunPage } from "./pages/NewRunPage";
import { RunHistoryPage } from "./pages/RunHistoryPage";
import { SettingsPage } from "./pages/SettingsPage";
import { TraceViewerPage } from "./pages/TraceViewerPage";
import { WorkflowTemplatesPage } from "./pages/WorkflowTemplatesPage";

const router = createBrowserRouter([
  {
    path: "/",
    element: <Layout />,
    children: [
      { index: true, element: <WorkflowTemplatesPage /> },
      { path: "runs/new", element: <NewRunPage /> },
      { path: "runs/:runId", element: <ExecutionPage /> },
      { path: "runs/:runId/trace", element: <TraceViewerPage /> },
      { path: "history", element: <RunHistoryPage /> },
      { path: "settings", element: <SettingsPage /> },
      { path: "*", element: <Navigate to="/" replace /> },
    ],
  },
]);

export default function App() {
  return <RouterProvider router={router} />;
}

