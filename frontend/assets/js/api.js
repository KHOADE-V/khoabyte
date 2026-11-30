async function api(path, options={}) {
  const base = window.KHOABYTE_API_BASE || "";
  const response = await fetch(base + path, {headers:{"Content-Type":"application/json"}, ...options});
  const data = await response.json().catch(()=>({detail:"Resposta inválida do servidor"}));
  if (!response.ok) throw new Error(data.detail || `HTTP ${response.status}`);
  return data;
}
function showResult(data, element="result") {
  document.getElementById(element).textContent = JSON.stringify(data,null,2);
}
