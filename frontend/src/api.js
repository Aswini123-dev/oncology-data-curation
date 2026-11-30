const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";

class ApiError extends Error {
  constructor(message, errors = [], status = 500) {
    super(message);
    this.errors = errors;
    this.status = status;
  }
}

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    let errors = [];
    try {
      const data = await response.json();
      if (data?.detail) {
        if (typeof data.detail === "string") {
          message = data.detail;
        } else if (typeof data.detail === "object") {
          message = data.detail.message || message;
          errors = Array.isArray(data.detail.errors) ? data.detail.errors : [];
        } else if (Array.isArray(data.detail)) {
          errors = data.detail.map((item) => item.msg || JSON.stringify(item));
        }
      }
    } catch {
      // Fallback to generic message
    }
    throw new ApiError(message, errors, response.status);
  }

  return response.json();
}

export const api = {
  getHealth: () => request("/health"),
  getDemoNotes: () => request("/demo-notes"),
  getDashboard: () => request("/dashboard"),
  extractNote: (payload) =>
    request("/records/extract", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  createRecord: (payload) =>
    request("/records", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  listRecords: ({ reviewStatus, cancerType, q } = {}) => {
    const params = new URLSearchParams();
    if (reviewStatus && reviewStatus !== "all") params.set("review_status", reviewStatus);
    if (cancerType && cancerType !== "all") params.set("cancer_type", cancerType);
    if (q && q.trim()) params.set("q", q.trim());
    const qs = params.toString();
    return request(`/records${qs ? `?${qs}` : ""}`);
  },
  getRecord: (id) => request(`/records/${id}`),
  updateRecord: (id, payload) =>
    request(`/records/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  approveRecord: (id, allowHistoricalDates = false) =>
    request(`/records/${id}/approve`, {
      method: "POST",
      body: JSON.stringify({ allow_historical_dates: allowHistoricalDates }),
    }),
  csvExportUrl: `${API_BASE}/export/csv`,
};

export { ApiError };
