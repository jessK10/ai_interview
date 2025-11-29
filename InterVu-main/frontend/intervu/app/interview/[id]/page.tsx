"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";

export default function InterviewDetailPage() {
  const { id } = useParams();
  const router = useRouter();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) return;

    (async () => {
      const res = await fetch(`http://localhost:8000/interview/${id}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) setData(await res.json());
    })();
  }, [id]);

  if (!data) return <p className="text-gray-400">Loading...</p>;

  const handleDelete = async () => {
    const token = localStorage.getItem("token");
    if (!token) return;

    const res = await fetch(`http://localhost:8000/interview/${id}`, {
      method: "DELETE",
      headers: { Authorization: `Bearer ${token}` },
    });

    if (res.ok) {
      router.push("/dashboard"); // go back after deleting
    } else {
      alert("Failed to delete interview");
    }
  };

  return (
    <div className="min-h-screen bg-black text-white p-10 space-y-6">
      {/* Top buttons */}
      <div className="flex gap-4">
        <Button
          className="bg-purple-600 hover:bg-purple-700 rounded-lg px-5 py-2"
          onClick={() => router.push("/dashboard")}
        >
          ← Back to Dashboard
        </Button>

        <Button
          className="bg-red-600 hover:bg-red-700 rounded-lg px-5 py-2"
          onClick={handleDelete}
        >
          🗑 Delete Interview
        </Button>
      </div>

      {/* Title */}
      <h2 className="text-2xl font-bold">Interview Review</h2>

      {/* Questions & Answers */}
      <ul className="space-y-4">
        {data.questions.map((q: string, i: number) => (
          <li
            key={i}
            className="bg-gray-900 p-4 rounded-lg border border-gray-700"
          >
            <p>
              <strong>Q{i + 1}:</strong> {q}
            </p>
            <p>
              <strong>A:</strong> {data.answers[i] || "No answer"}
            </p>
          </li>
        ))}
      </ul>
    </div>
  );
}
