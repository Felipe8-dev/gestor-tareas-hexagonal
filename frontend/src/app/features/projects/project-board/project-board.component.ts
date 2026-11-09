import { Component, computed, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { Task, TaskStatus } from '../../../core/models/task.model';
import { TaskGateway } from '../../../core/ports/task-gateway';

const BOARD_COLUMNS: { status: TaskStatus; label: string }[] = [
  { status: 'TODO', label: 'Por hacer' },
  { status: 'IN_PROGRESS', label: 'En progreso' },
  { status: 'DONE', label: 'Hecho' },
  { status: 'ARCHIVED', label: 'Archivado' },
];

@Component({
  selector: 'app-project-board',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './project-board.component.html',
})
export class ProjectBoardComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly tasks = inject(TaskGateway);
  private readonly fb = inject(FormBuilder);

  readonly columns = BOARD_COLUMNS;
  readonly projectId = Number(this.route.snapshot.paramMap.get('id'));
  readonly taskList = signal<Task[]>([]);
  readonly creating = signal(false);

  readonly form = this.fb.nonNullable.group({
    title: ['', Validators.required],
    description: [''],
  });

  tasksFor(status: TaskStatus) {
    return computed(() => this.taskList().filter((task) => task.status === status))();
  }

  constructor() {
    this.reload();
  }

  reload(): void {
    this.tasks.listByProject(this.projectId).subscribe((tasks) => this.taskList.set(tasks));
  }

  createTask(): void {
    if (this.form.invalid) {
      return;
    }
    this.creating.set(true);
    this.tasks.create(this.projectId, this.form.getRawValue()).subscribe({
      next: () => {
        this.creating.set(false);
        this.form.reset({ title: '', description: '' });
        this.reload();
      },
      error: () => this.creating.set(false),
    });
  }

  moveTo(task: Task, status: TaskStatus): void {
    this.tasks.changeStatus(task.id, status).subscribe({
      next: () => this.reload(),
      error: () => alert('Esa transición de estado no está permitida.'),
    });
  }

  deleteTask(taskId: number): void {
    this.tasks.delete(taskId).subscribe(() => this.reload());
  }

  statusLabel(status: TaskStatus): string {
    return BOARD_COLUMNS.find((column) => column.status === status)?.label ?? status;
  }

  // UI hint only; the backend Task entity is the single source of
  // truth for which transitions are legal (see change_status in
  // apps/tasks/domain/entities.py) and re-validates on every request.
  nextStatuses(status: TaskStatus): TaskStatus[] {
    switch (status) {
      case 'TODO':
        return ['IN_PROGRESS', 'ARCHIVED'];
      case 'IN_PROGRESS':
        return ['TODO', 'DONE', 'ARCHIVED'];
      case 'DONE':
        return ['IN_PROGRESS', 'ARCHIVED'];
      default:
        return [];
    }
  }
}
