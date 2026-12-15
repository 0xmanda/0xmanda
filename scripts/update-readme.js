// Update bagian "Proyek Terbaru" di README.md (Node 18+, tanpa dependency).
// Usage: GH_USER=username GITHUB_TOKEN=xxx node scripts/update-readme.js
const fs = require("fs");

const USER = process.env.GH_USER || "USERNAME";
const TOKEN = process.env.GITHUB_TOKEN;
const START = "<!--REPOS:START-->";
const END = "<!--REPOS:END-->";

async function main() {
  const headers = { "User-Agent": "profile-gen", Accept: "application/vnd.github+json" };
  if (TOKEN) headers.Authorization = `Bearer ${TOKEN}`;

  const res = await fetch(
    `https://api.github.com/users/${USER}/repos?sort=pushed&per_page=30&type=owner`,
    { headers }
  );
  if (!res.ok) throw new Error(`GitHub API ${res.status}`);
  const repos = (await res.json())
    .filter((r) => !r.fork && r.name.toLowerCase() !== USER.toLowerCase())
    .slice(0, 5);

  const rows = repos.map((r) => {
    const desc = (r.description || "-").replace(/\|/g, "\\|");
    return `| [${r.name}](${r.html_url}) | ${desc} | ${r.language || "-"} | ⭐ ${r.stargazers_count} |`;
  });
  const table = ["| Repo | Deskripsi | Bahasa | Star |", "|---|---|---|---|", ...rows].join("\n");

  let md = fs.readFileSync("README.md", "utf8");
  const re = new RegExp(`${START}[\\s\\S]*?${END}`);
  if (!re.test(md)) throw new Error("Marker REPOS tidak ditemukan di README.md");
  md = md.replace(re, `${START}\n${table}\n${END}`);
  fs.writeFileSync("README.md", md);
  console.log(`README diperbarui dengan ${repos.length} repo.`);
}

main().catch((e) => { console.error(e); process.exit(1); });
