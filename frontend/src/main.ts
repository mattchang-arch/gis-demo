import { createApp } from "vue";
import { Quasar, Dark } from "quasar";
import "@quasar/extras/material-icons/material-icons.css";
import "quasar/dist/quasar.css";
import "./css/app.css";
import App from "./App.vue";
import router from "./router";

const app = createApp(App);
app.use(Quasar, {
  plugins: { Dark },
});
app.use(router);
app.mount("#app");
