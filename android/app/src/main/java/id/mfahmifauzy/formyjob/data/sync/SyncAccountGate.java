package id.mfahmifauzy.formyjob.data.sync;

import java.util.concurrent.locks.ReentrantReadWriteLock;

public final class SyncAccountGate {
    private static final ReentrantReadWriteLock LOCK = new ReentrantReadWriteLock(true);

    private SyncAccountGate() {
    }

    public static void lockSyncRequest() {
        LOCK.readLock().lock();
    }

    public static void unlockSyncRequest() {
        LOCK.readLock().unlock();
    }

    public static void lockSessionChange() {
        LOCK.writeLock().lock();
    }

    public static void unlockSessionChange() {
        LOCK.writeLock().unlock();
    }
}
