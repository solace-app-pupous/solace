import { Component } from '@angular/core';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  template: `
    <div style="display:flex;align-items:center;justify-content:center;height:100vh;flex-direction:column;gap:16px;">
      <span style="font-size:4rem;">🌿</span>
      <h1>Welcome to Solace</h1>
      <p>Dashboard coming in Chapter 2.5!</p>
    </div>
  `,
})
export class DashboardComponent {}