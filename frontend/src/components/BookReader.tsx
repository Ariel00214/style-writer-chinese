import {useEffect, useRef, useState} from 'react';
import type {PointerEvent as ReactPointerEvent} from 'react';
import {BookOpen, ChevronLeft, ChevronRight, X} from 'lucide-react';

const PAGE_SIZE = 320;
export function paginateText(text: string): string[] {
  const chars = Array.from(text);
  if (!chars.length) return [''];
  const pages: string[] = [];
  for (let i = 0; i < chars.length; i += PAGE_SIZE) pages.push(chars.slice(i, i + PAGE_SIZE).join(''));
  return pages;
}

type Props = {title: string; text: string; subtitle?: string};
type Turn = {direction: number; text: string; page: number} | null;

export function BookReader({title, text, subtitle}: Props) {
  const [opened, setOpened] = useState(false);
  const [index, setIndex] = useState(0);
  const [single, setSingle] = useState(() => window.matchMedia('(max-width: 720px)').matches);
  const [turn, setTurn] = useState<Turn>(null);
  const scene = useRef<HTMLDivElement>(null);
  const gesture = useRef<{x: number; y: number; id: number} | null>(null);
  const lastTurn = useRef(0);
  const wheelDelta = useRef(0);
  const lastWheel = useRef(0);
  const navigation = useRef<(direction: number) => boolean>(() => false);
  const pages = paginateText(text);
  const step = single ? 1 : 2;
  const lastIndex = Math.floor((pages.length - 1) / step) * step;
  const moving = useRef(false);

  useEffect(() => {
    const media = window.matchMedia('(max-width: 720px)');
    const resize = () => {
      setSingle(media.matches);
      setIndex(i => media.matches ? i : Math.floor(i / 2) * 2);
      setTurn(null);
      moving.current = false;
    };
    media.addEventListener('change', resize);
    return () => media.removeEventListener('change', resize);
  }, []);

  function navigate(direction: number): boolean {
    if (!opened || moving.current || Date.now() - lastTurn.current < 650) return false;
    const next = Math.max(0, Math.min(lastIndex, index + direction * step));
    if (next === index) return false;
    lastTurn.current = Date.now();
    wheelDelta.current = 0;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!reduced) {
      moving.current = true;
      setTurn({direction, text: pages[index + (direction > 0 && step === 2 ? 1 : 0)] ?? '', page: index + (direction > 0 && step === 2 ? 2 : 1)});
    }
    setIndex(next);
    return true;
  }
  navigation.current = navigate;

  useEffect(() => {
    if (!turn) return;
    const timer = window.setTimeout(() => {setTurn(null); moving.current = false;}, 600);
    return () => window.clearTimeout(timer);
  }, [turn]);

  useEffect(() => {
    const node = scene.current;
    if (!node) return;
    function wheel(e: WheelEvent) {
      if (!opened || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || !e.deltaY) return;
      const scroll = (e.target as HTMLElement).closest<HTMLElement>('.book-page-text');
      if (scroll && scroll.scrollHeight > scroll.clientHeight + 1) {
        const canScroll = e.deltaY > 0
          ? scroll.scrollTop + scroll.clientHeight < scroll.scrollHeight - 1
          : scroll.scrollTop > 1;
        if (canScroll) return;
      }
      const direction = Math.sign(e.deltaY);
      const atBoundary = direction < 0 ? index === 0 : index >= lastIndex;
      if (atBoundary && !moving.current) return;
      e.preventDefault();
      if (Date.now() - lastWheel.current > 220) wheelDelta.current = 0;
      lastWheel.current = Date.now();
      const delta = e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? node!.clientHeight : 1);
      if (wheelDelta.current && Math.sign(wheelDelta.current) !== direction) wheelDelta.current = 0;
      wheelDelta.current += delta;
      if (Math.abs(wheelDelta.current) >= 80) navigation.current(direction);
    }
    node.addEventListener('wheel', wheel, {passive: false});
    return () => node.removeEventListener('wheel', wheel);
  }, [opened, index, lastIndex]);

  function pointerDown(e: ReactPointerEvent<HTMLDivElement>) {
    if (!opened || !e.isPrimary || e.button !== 0) return;
    const target = e.target as HTMLElement;
    if (target.closest('button, a, input, textarea, .book-page-text')) return;
    gesture.current = {x: e.clientX, y: e.clientY, id: e.pointerId};
    e.currentTarget.setPointerCapture(e.pointerId);
  }
  function pointerUp(e: ReactPointerEvent<HTMLDivElement>) {
    const start = gesture.current;
    gesture.current = null;
    if (!start || start.id !== e.pointerId) return;
    if (e.currentTarget.hasPointerCapture(e.pointerId)) e.currentTarget.releasePointerCapture(e.pointerId);
    const dx = e.clientX - start.x;
    const dy = e.clientY - start.y;
    if (Math.abs(dx) >= 55 && Math.abs(dx) > Math.abs(dy) * 1.3) navigate(dx < 0 ? 1 : -1);
  }
  const range = pages.length === 1 ? '第 1 页，共 1 页'
    : '第 ' + (index + 1) + (step === 2 && index + 1 < pages.length ? '–' + Math.min(index + step, pages.length) : '') + ' 页，共 ' + pages.length + ' 页';

  return <section className="book-reader" aria-label="作品书本阅读">
    <div className="book-reader-heading"><span><BookOpen size={16}/>作品阅读</span>
      {opened && <button onClick={() => {setOpened(false); setTurn(null); moving.current = false;}}><X size={14}/>合上书本</button>}
    </div>
    <div ref={scene} className={'book-scene ' + (opened ? 'is-open' : 'is-closed')}
      tabIndex={0} role="group" aria-label="书本" aria-describedby="book-help"
      onPointerDown={pointerDown} onPointerUp={pointerUp}
      onPointerCancel={() => {gesture.current = null;}}
      onLostPointerCapture={() => {gesture.current = null;}}
      onKeyDown={e => {
        if (e.target !== e.currentTarget || !opened || e.altKey || e.ctrlKey || e.metaKey) return;
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
          if (navigation.current(e.key === 'ArrowRight' ? 1 : -1)) e.preventDefault();
        }
      }}>
      {!opened ? <button className="book-cover" onClick={() => setOpened(true)} aria-label="打开书本">
        <span className="book-cover-top">文风修缮</span><BookOpen size={28}/>
        <strong>{title || '未命名作品'}</strong>
        {subtitle && <span className="book-cover-subtitle">{subtitle}</span>}
        <span className="book-cover-open">打开阅读 <ChevronRight size={15}/></span>
      </button> : <div className={'book-spread ' + (single ? 'single-page' : '')}>
        {Array.from({length: step}, (_, offset) => {
          const pageIndex = index + offset;
          return <article className={'book-page ' + (offset === 0 ? 'page-left' : 'page-right')} key={pageIndex} aria-label={'第 ' + (pageIndex + 1) + ' 页'}>
            <header><span>{title || '未命名作品'}</span><span>{subtitle}</span></header>
            <div className="book-page-text" tabIndex={0}>{pages[pageIndex] ?? <span className="book-end">本篇完</span>}</div>
            <footer>{pageIndex < pages.length ? pageIndex + 1 : '完'}</footer>
          </article>;
        })}
        {turn && <div className={'book-turn ' + (turn.direction > 0 ? 'turn-forward' : 'turn-backward')} aria-hidden="true">
          <div className="book-turn-content">{turn.text}</div><span>{turn.page}</span>
        </div>}
      </div>}
    </div>
    <p className="book-help" id="book-help">{opened ? '滚轮翻页 · 拖动页边翻页 · 方向键或按钮切换' : '打开书本，阅读这篇作品'}</p>
    {opened && <div className="book-navigation">
      <button aria-label="上一页" disabled={index === 0 || !!turn} onClick={() => navigate(-1)}><ChevronLeft size={17}/><span>上一页</span></button>
      <span role="status" aria-live="polite" aria-atomic="true">{range}</span>
      <button aria-label="下一页" disabled={index >= lastIndex || !!turn} onClick={() => navigate(1)}><span>下一页</span><ChevronRight size={17}/></button>
    </div>}
  </section>;
}
