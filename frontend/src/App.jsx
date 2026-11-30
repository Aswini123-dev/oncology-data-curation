import { BrowserRouter, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import DashboardPage from "./pages/DashboardPage";
import ExportPage from "./pages/ExportPage";
import NewCurationPage from "./pages/NewCurationPage";
import RecordReviewPage from "./pages/RecordReviewPage";
import RecordsListPage from "./pages/RecordsListPage";

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/new" element={<NewCurationPage />} />
          <Route path="/records" element={<RecordsListPage />} />
          <Route path="/records/:id" element={<RecordReviewPage />} />
          <Route path="/export" element={<ExportPage />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}
