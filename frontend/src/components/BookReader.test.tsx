// @vitest-environment jsdom
import {act, cleanup, fireEvent, render, screen} from '@testing-library/react';
import {afterEach, beforeEach, describe, expect, it, vi} from 'vitest';
import {BookReader, paginateText} from './BookReader';

let narrow = false;
let reduced = false;
beforeEach(() => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date('2026-12-06T08:00:00Z'));
  vi.stubGlobal('matchMedia', vi.fn((query: string) => ({
    matches: query.includes('max-width') ? narrow : reduced, media: query,
    addEventListener: vi.fn(), removeEventListener: vi.fn()
  })));
});
afterEach(() => {cleanup(); vi.useRealTimers(); vi.unstubAllGlobals(); narrow = false; reduced = false;});
const text = '甲'.repeat(320) + '乙'.repeat(320) + '丙'.repeat(320) + '丁'.repeat(320);
function open() {render(<BookReader title="测试作品" text={text}/>); fireEvent.click(screen.getByRole('button', {name: '打开书本'}));}
describe('BookReader content and navigation', () => {
  it('preserves every character, whitespace and astral Unicode across pagination', () => {
    const original = '  开头' + String.fromCharCode(10, 10) + '中😀文'.repeat(400) + String.fromCharCode(10) + '结尾  ';
    const pages = paginateText(original);
    expect(pages.join('')).toBe(original);
    expect(pages.every(p => Array.from(p).length <= 320)).toBe(true);
  });
  it('uses wheel inside the book and releases normal scrolling at the last spread', () => {
    open();
    const scene = screen.getByRole('group', {name: '书本'});
    const wheel = new WheelEvent('wheel', {deltaY: 100, cancelable: true, bubbles: true});
    fireEvent(scene, wheel);
    expect(wheel.defaultPrevented).toBe(true);
    expect(screen.getByRole('status').textContent).toContain('第 3–4 页');
    act(() => {vi.advanceTimersByTime(700);});
    const boundary = new WheelEvent('wheel', {deltaY: 100, cancelable: true, bubbles: true});
    fireEvent(scene, boundary);
    expect(boundary.defaultPrevented).toBe(false);
    expect((screen.getByRole('button', {name: '下一页'}) as HTMLButtonElement).disabled).toBe(true);
    fireEvent.click(screen.getByRole('button', {name: '上一页'}));
    expect(screen.getByRole('status').textContent).toContain('第 1–2 页');
  });
  it('does not consume zoom gestures', () => {
    open();
    const zoom = new WheelEvent('wheel', {deltaY: 100, ctrlKey: true, cancelable: true, bubbles: true});
    fireEvent(screen.getByRole('group', {name: '书本'}), zoom);
    expect(zoom.defaultPrevented).toBe(false);
    expect(screen.getByRole('status').textContent).toContain('第 1–2 页');
  });
  it('supports keyboard navigation with reduced motion', () => {
    reduced = true; open();
    fireEvent.keyDown(screen.getByRole('group', {name: '书本'}), {key: 'ArrowRight'});
    expect(screen.getByRole('status').textContent).toContain('第 3–4 页');
    expect(document.querySelector('.book-turn')).toBeNull();
  });
  it('shows one page on mobile without skipping the next page', () => {
    narrow = true; reduced = true; open();
    expect(screen.getByRole('status').textContent).toContain('第 1 页');
    fireEvent.click(screen.getByRole('button', {name: '下一页'}));
    expect(screen.getByRole('status').textContent).toContain('第 2 页');
    expect(screen.getByLabelText('第 2 页').textContent).toContain('乙');
  });
});
