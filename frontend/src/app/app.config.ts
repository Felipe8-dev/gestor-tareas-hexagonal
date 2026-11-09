import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { ApplicationConfig, provideBrowserGlobalErrorListeners } from '@angular/core';
import { provideRouter } from '@angular/router';
import { routes } from './app.routes';
import { HttpProjectGateway } from './core/adapters/http-project-gateway';
import { HttpTaskGateway } from './core/adapters/http-task-gateway';
import { authInterceptor } from './core/interceptors/auth.interceptor';
import { ProjectGateway } from './core/ports/project-gateway';
import { TaskGateway } from './core/ports/task-gateway';

export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    provideRouter(routes),
    provideHttpClient(withInterceptors([authInterceptor])),
    // Composition root: binds each port to its concrete adapter.
    // Swapping HttpProjectGateway/HttpTaskGateway for another
    // implementation here is the only change needed anywhere in the app.
    { provide: ProjectGateway, useClass: HttpProjectGateway },
    { provide: TaskGateway, useClass: HttpTaskGateway },
  ],
};
