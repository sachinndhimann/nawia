import http from "k6/http";
import { check, sleep } from "k6";

const BASE_URL = __ENV.BASE_URL || "http://localhost:8000";
const CITY = __ENV.CITY || "Dharamshala";
const FROM = __ENV.FROM || "2026-01-01";
const TO = __ENV.TO || "2026-03-01";

export const options = {
  scenarios: {
    public_read_load: {
      executor: "constant-vus",
      vus: 10,
      duration: "2m",
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.02"],
    http_req_duration: ["p(95)<800"],
  },
};

export default function () {
  const overview = http.get(`${BASE_URL}/v1/public/cities/${CITY}/overview?from=${FROM}&to=${TO}`);
  check(overview, {
    "overview status 200": (r) => r.status === 200,
    "overview has rescue_count": (r) => r.body.includes("rescue_count"),
  });

  const zones = http.get(`${BASE_URL}/v1/public/cities/${CITY}/zones?from=${FROM}&to=${TO}`);
  check(zones, {
    "zones status 200": (r) => r.status === 200,
  });

  sleep(1);
}
